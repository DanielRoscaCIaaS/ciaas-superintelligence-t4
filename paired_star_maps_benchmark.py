from __future__ import annotations

import argparse
import json
import math
import random
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import yaml
from codecarbon import EmissionsTracker
from datasets import Dataset
from peft import LoraConfig, get_peft_model
from transformers import (AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig,
    DataCollatorForLanguageModeling, Trainer, TrainerCallback, TrainingArguments)

ROOT = Path(__file__).resolve().parent
ARMS = ("baseline_flat", "ciaas_dsl", "scrambled_prior")


def load(path):
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8-sig").splitlines() if x.strip()]


def seed_all(seed):
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed); torch.cuda.manual_seed_all(seed)


def validate(groups):
    ids = None
    for arm, rows in groups.items():
        if len(rows) != 22 or {r["arm"] for r in rows} != {arm}:
            raise ValueError(f"{arm}: expected exactly 22 correctly labelled rows")
        current = {r["record_id"] for r in rows}
        ids = current if ids is None else ids
        if current != ids: raise ValueError("Arm record IDs differ")
        if pd.Series([r["split"] for r in rows]).value_counts().to_dict() != {"train":16,"eval":3,"test":3}:
            raise ValueError(f"{arm}: split must be 16/3/3")
    for rid in sorted(ids):
        rows = [{r["record_id"]:r for r in groups[a]}[rid] for a in ARMS]
        for field in ("system","split","fact","source_url","evidence_status","claim_level"):
            if len({r[field] for r in rows}) != 1: raise ValueError(f"{rid}: metadata mismatch {field}")


def equalize(groups, tokenizer, max_length):
    by_arm = {a:{r["record_id"]:r for r in rows} for a,rows in groups.items()}
    out = {a:[] for a in ARMS}; audit=[]
    for rid in sorted(by_arm[ARMS[0]]):
        tokenized = {a:tokenizer(by_arm[a][rid]["text"], add_special_tokens=True)["input_ids"] for a in ARMS}
        used = min(max_length, *(len(v) for v in tokenized.values()))
        if used < 16: raise ValueError(f"{rid}: fewer than 16 equalizable tokens")
        split = by_arm[ARMS[0]][rid]["split"]
        for arm in ARMS: out[arm].append({"record_id":rid,"split":split,"input_ids":tokenized[arm][:used]})
        audit.append({"record_id":rid,"split":split,"equalized_tokens_each_arm":used,
            **{f"{a}_original_tokens":len(tokenized[a]) for a in ARMS}})
    return out, pd.DataFrame(audit)


def dataset(rows, split):
    return Dataset.from_list([{"input_ids":r["input_ids"],"attention_mask":[1]*len(r["input_ids"])} for r in rows if r["split"]==split])


def model_for(cfg):
    quant=BitsAndBytesConfig(load_in_4bit=True,bnb_4bit_quant_type="nf4",bnb_4bit_compute_dtype=torch.float16,bnb_4bit_use_double_quant=True)
    model=AutoModelForCausalLM.from_pretrained(cfg["model_name"],quantization_config=quant,device_map="auto")
    return get_peft_model(model,LoraConfig(task_type="CAUSAL_LM",r=cfg["lora_r"],lora_alpha=cfg["lora_alpha"],lora_dropout=cfg["lora_dropout"],target_modules=["q_proj","v_proj"]))


class Curve(TrainerCallback):
    def __init__(self): self.rows=[]
    def on_log(self,args,state,control,logs=None,**kwargs):
        if logs and "loss" in logs: self.rows.append({"step":int(state.global_step),"train_loss":float(logs["loss"])})


def first_step(curve, threshold):
    hit=curve[curve.train_loss <= threshold]
    return None if hit.empty else int(hit.iloc[0].step)


def run_arm(arm, rows, tokenizer, cfg, output):
    seed_all(cfg["seed"]); model=model_for(cfg); run_dir=output/arm/f"seed_{cfg['seed']}"; run_dir.mkdir(parents=True,exist_ok=True)
    curve=Curve()
    trainer=Trainer(model=model,args=TrainingArguments(output_dir=str(run_dir/"checkpoints"),num_train_epochs=cfg["train_epochs"],per_device_train_batch_size=cfg["batch_size"],per_device_eval_batch_size=cfg["batch_size"],gradient_accumulation_steps=cfg["gradient_accumulation_steps"],learning_rate=cfg["learning_rate"],logging_strategy="steps",logging_steps=1,save_strategy="no",report_to="none",fp16=True,seed=cfg["seed"],data_seed=cfg["seed"]),train_dataset=dataset(rows,"train"),eval_dataset=dataset(rows,"eval"),data_collator=DataCollatorForLanguageModeling(tokenizer=tokenizer,mlm=False),callbacks=[curve])
    tracker=EmissionsTracker(project_name=f"CIaaS-Star-Maps-{arm}-seed-{cfg['seed']}",output_dir=str(run_dir),output_file="emissions.csv",measure_power_secs=1,log_level="error")
    tracker.start(); started=time.perf_counter(); train=trainer.train(); val=trainer.evaluate(); energy_kwh=float(tracker.stop() or 0.0); test=trainer.evaluate(dataset(rows,"test"),metric_key_prefix="test")
    curve_df=pd.DataFrame(curve.rows); curve_df.to_csv(run_dir/"steps_to_target_curve.csv",index=False)
    result={"layer":"star_maps_22_v1","arm":arm,"gpu":torch.cuda.get_device_name(0),"seed":cfg["seed"],"train_steps":train.global_step,"elapsed_seconds":time.perf_counter()-started,"energy_kwh_total":energy_kwh,"energy_wh_total":energy_kwh*1000,"validation_loss":val["eval_loss"],"test_loss":test["test_loss"],"test_perplexity":math.exp(min(test["test_loss"],20))}
    for threshold in (5.5,5.0,4.5): result[f"steps_to_train_loss_{str(threshold).replace('.','_')}"]=first_step(curve_df,threshold)
    del trainer,model; torch.cuda.empty_cache(); return result


def main():
    p=argparse.ArgumentParser(); p.add_argument("--config",type=Path,default=ROOT/"config.yaml"); p.add_argument("--seed",type=int); args=p.parse_args()
    cfg=yaml.safe_load(args.config.read_text(encoding="utf-8")); cfg["seed"]=args.seed if args.seed is not None else cfg["seed"]
    if not torch.cuda.is_available() or "T4" not in torch.cuda.get_device_name(0): raise RuntimeError("Controlled benchmark requires NVIDIA T4")
    paths={a:ROOT/"data"/f"star_maps_{a}_22_v1.jsonl" for a in ARMS}; groups={a:load(p) for a,p in paths.items()}; validate(groups)
    tok=AutoTokenizer.from_pretrained(cfg["model_name"]); tok.pad_token=tok.eos_token; paired,audit=equalize(groups,tok,cfg["max_length"])
    output=ROOT/"outputs"/"star_maps_test_2"; output.mkdir(parents=True,exist_ok=True); audit.to_csv(output/"token_equalization_audit.csv",index=False)
    results=[run_arm(a,paired[a],tok,cfg,output) for a in ARMS]; pd.DataFrame(results).to_csv(output/f"results_seed_{cfg['seed']}.csv",index=False); print(pd.DataFrame(results).to_string(index=False))


if __name__=="__main__": main()

