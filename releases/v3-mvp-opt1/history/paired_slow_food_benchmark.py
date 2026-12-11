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
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
    DataCollatorForLanguageModeling,
    Trainer,
    TrainingArguments,
)

ROOT = Path(__file__).resolve().parent
PROJECT_NAME = (
    "CIaaS Superintelligence — Civilizational Infrastructure as a Service "
    "for Superintelligence Future"
)
MATCH_FIELDS = (
    "record_id", "pair_id", "map", "split", "romanian_node",
    "comparison_node", "comparison_country", "claim_level",
)


def load_jsonl(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def seed_everything(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def validate_rows(baseline_rows: list[dict], ciaas_rows: list[dict], allow_provisional: bool) -> None:
    if len(baseline_rows) != 22 or len(ciaas_rows) != 22:
        raise ValueError("The controlled Slow Food study requires exactly 22 records per arm.")
    baseline = {row["pair_id"]: row for row in baseline_rows}
    ciaas = {row["pair_id"]: row for row in ciaas_rows}
    if set(baseline) != set(ciaas):
        raise ValueError("Baseline and CIaaS pair IDs do not match.")
    for pair_id in sorted(baseline):
        left, right = baseline[pair_id], ciaas[pair_id]
        for field in MATCH_FIELDS:
            if left.get(field) != right.get(field):
                raise ValueError(f"Metadata mismatch for {pair_id}: {field}")
        if left["comparison_country"] not in {"China", "USA"}:
            raise ValueError(f"Out-of-scope geography in {pair_id}.")
        if not allow_provisional:
            for row in (left, right):
                if row.get("evidence_status") != "open_verified":
                    raise ValueError(
                        f"{pair_id} is not release-ready. Run only after the final provenance "
                        "audit or pass --allow-provisional for a non-claiming pipeline run."
                    )
    expected = {"train": 16, "eval": 3, "test": 3}
    for arm in (baseline_rows, ciaas_rows):
        counts = pd.Series([row["split"] for row in arm]).value_counts().to_dict()
        if counts != expected:
            raise ValueError(f"Expected split {expected}; found {counts}.")


def equalize_pairs(baseline_rows, ciaas_rows, tokenizer, max_length: int):
    baseline = {row["pair_id"]: row for row in baseline_rows}
    ciaas = {row["pair_id"]: row for row in ciaas_rows}
    paired = {"baseline": [], "ciaas": []}
    audit = []
    for pair_id in sorted(baseline):
        left, right = baseline[pair_id], ciaas[pair_id]
        left_ids = tokenizer(left["text"], add_special_tokens=True)["input_ids"]
        right_ids = tokenizer(right["text"], add_special_tokens=True)["input_ids"]
        used = min(len(left_ids), len(right_ids), max_length)
        if used < 16:
            raise ValueError(f"Pair {pair_id} has fewer than 16 usable tokens.")
        common = {
            "pair_id": pair_id,
            "split": left["split"],
            "comparison_country": left["comparison_country"],
        }
        paired["baseline"].append({**common, "input_ids": left_ids[:used]})
        paired["ciaas"].append({**common, "input_ids": right_ids[:used]})
        audit.append({
            **common,
            "baseline_original_tokens": len(left_ids),
            "ciaas_original_tokens": len(right_ids),
            "equalized_tokens_each_arm": used,
            "baseline_tokens_removed": len(left_ids) - used,
            "ciaas_tokens_removed": len(right_ids) - used,
        })
    return paired, pd.DataFrame(audit)


def new_model(cfg: dict):
    quant = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.float16,
        bnb_4bit_use_double_quant=True,
    )
    model = AutoModelForCausalLM.from_pretrained(
        cfg["model_name"], quantization_config=quant, device_map="auto"
    )
    lora = LoraConfig(
        task_type="CAUSAL_LM",
        r=cfg["lora_r"],
        lora_alpha=cfg["lora_alpha"],
        lora_dropout=cfg["lora_dropout"],
        target_modules=["q_proj", "v_proj"],
    )
    return get_peft_model(model, lora)


def as_dataset(rows: list[dict], split: str) -> Dataset:
    selected = [
        {"input_ids": row["input_ids"], "attention_mask": [1] * len(row["input_ids"])}
        for row in rows if row["split"] == split
    ]
    return Dataset.from_list(selected)


def run_arm(arm: str, rows: list[dict], tokenizer, cfg: dict, output: Path) -> dict:
    seed_everything(cfg["seed"])
    model = new_model(cfg)
    run_dir = output / arm
    run_dir.mkdir(parents=True, exist_ok=True)
    trainer = Trainer(
        model=model,
        args=TrainingArguments(
            output_dir=str(run_dir / "checkpoints"),
            num_train_epochs=cfg["train_epochs"],
            per_device_train_batch_size=cfg["batch_size"],
            per_device_eval_batch_size=cfg["batch_size"],
            gradient_accumulation_steps=cfg["gradient_accumulation_steps"],
            learning_rate=cfg["learning_rate"],
            logging_strategy="no",
            save_strategy="no",
            report_to="none",
            fp16=True,
            seed=cfg["seed"],
            data_seed=cfg["seed"],
        ),
        train_dataset=as_dataset(rows, "train"),
        eval_dataset=as_dataset(rows, "eval"),
        data_collator=DataCollatorForLanguageModeling(tokenizer=tokenizer, mlm=False),
    )
    tracker = EmissionsTracker(
        project_name=f"CIaaS-Slow-Food-22-{arm}",
        output_dir=str(run_dir),
        output_file="emissions.csv",
        measure_power_secs=1,
        log_level="error",
    )
    tracker.start()
    started = time.perf_counter()
    train_result = trainer.train()
    validation = trainer.evaluate()
    energy_kwh = tracker.stop() or 0.0
    test_metrics = trainer.evaluate(as_dataset(rows, "test"), metric_key_prefix="test")
    result = {
        "project": PROJECT_NAME,
        "layer": "slow_food_22_ro_cn_us_v2",
        "arm": arm,
        "gpu": torch.cuda.get_device_name(0),
        "seed": cfg["seed"],
        "train_steps": train_result.global_step,
        "elapsed_seconds": time.perf_counter() - started,
        "energy_wh_total": energy_kwh * 1000,
        "validation_loss": validation["eval_loss"],
        "validation_perplexity": math.exp(min(validation["eval_loss"], 20)),
        "test_loss": test_metrics["test_loss"],
        "test_perplexity": math.exp(min(test_metrics["test_loss"], 20)),
    }
    del trainer, model
    torch.cuda.empty_cache()
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=PROJECT_NAME)
    parser.add_argument("--config", type=Path, default=ROOT / "config.yaml")
    parser.add_argument("--baseline", type=Path, default=ROOT / "data" / "slow_food_baseline_22_v2.jsonl")
    parser.add_argument("--ciaas", type=Path, default=ROOT / "data" / "slow_food_ciaas_22_v2.jsonl")
    parser.add_argument("--allow-provisional", action="store_true")
    args = parser.parse_args()
    cfg = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    baseline_rows, ciaas_rows = load_jsonl(args.baseline), load_jsonl(args.ciaas)
    validate_rows(baseline_rows, ciaas_rows, args.allow_provisional)
    if not torch.cuda.is_available() or "T4" not in torch.cuda.get_device_name(0):
        raise RuntimeError("Controlled benchmark requires an NVIDIA T4.")
    tokenizer = AutoTokenizer.from_pretrained(cfg["model_name"])
    tokenizer.pad_token = tokenizer.eos_token
    paired, audit = equalize_pairs(baseline_rows, ciaas_rows, tokenizer, cfg["max_length"])
    output = ROOT / "outputs" / "slow_food_22_ro_cn_us_v2"
    output.mkdir(parents=True, exist_ok=True)
    audit.to_csv(output / "token_equalization_audit.csv", index=False)
    results = [
        run_arm("baseline_flat", paired["baseline"], tokenizer, cfg, output),
        run_arm("ciaas_dsl", paired["ciaas"], tokenizer, cfg, output),
    ]
    pd.DataFrame(results).to_csv(output / "paired_results.csv", index=False)
    (output / "project_name.txt").write_text(PROJECT_NAME, encoding="utf-8")
    print(pd.DataFrame(results).to_string(index=False))
    print(f"\nToken audit: {output / 'token_equalization_audit.csv'}")


if __name__ == "__main__":
    main()
