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


def seed_everything(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def load_rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def make_dataset(rows: list[dict], tokenizer, max_length: int) -> Dataset:
    ds = Dataset.from_list([{"text": row["text"]} for row in rows])

    def tokenize(batch):
        return tokenizer(batch["text"], truncation=True, max_length=max_length)

    return ds.map(tokenize, batched=True, remove_columns=["text"])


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


def train_one(model, tokenizer, train_ds, eval_ds, cfg, run_dir: Path) -> dict:
    args = TrainingArguments(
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
    )
    trainer = Trainer(
        model=model,
        args=args,
        train_dataset=train_ds,
        eval_dataset=eval_ds,
        data_collator=DataCollatorForLanguageModeling(tokenizer=tokenizer, mlm=False),
    )
    tracker = EmissionsTracker(
        project_name=run_dir.name,
        output_dir=str(run_dir),
        output_file="emissions.csv",
        measure_power_secs=1,
        log_level="error",
    )
    tracker.start()
    started = time.perf_counter()
    train_result = trainer.train()
    metrics = trainer.evaluate()
    energy_kwh = tracker.stop() or 0.0
    elapsed = time.perf_counter() - started
    return {
        "energy_wh_total": energy_kwh * 1000,
        "elapsed_seconds": elapsed,
        "train_steps": train_result.global_step,
        "eval_loss": metrics["eval_loss"],
        "perplexity": math.exp(min(metrics["eval_loss"], 20)),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=ROOT / "config.yaml")
    parser.add_argument("--data", type=Path, default=ROOT / "data" / "ciaas_maps_v0.jsonl")
    parser.add_argument("--mode", choices=["smoke", "study"], default="smoke")
    args = parser.parse_args()
    cfg = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    seed_everything(cfg["seed"])
    if not torch.cuda.is_available() or "T4" not in torch.cuda.get_device_name(0):
        raise RuntimeError("Benchmark requires an NVIDIA T4; select T4 GPU in Colab.")
    rows = load_rows(args.data)
    if args.mode == "study" and any(
        row.get("evidence_status") != "open_verified" for row in rows
    ):
        raise ValueError(
            "Study mode requires every row to have evidence_status=open_verified."
        )
    tokenizer = AutoTokenizer.from_pretrained(cfg["model_name"])
    tokenizer.pad_token = tokenizer.eos_token
    out_root = ROOT / cfg["output_dir"]
    out_root.mkdir(exist_ok=True)
    results = []

    # Arm A: each CIaaS map starts from the same pretrained model.
    for map_name in cfg["maps"]:
        model = new_model(cfg)
        train_rows = [r for r in rows if r["map"] == map_name and r["split"] == "train"]
        eval_rows = [r for r in rows if r["map"] == map_name and r["split"] == "eval"]
        run_dir = out_root / f"baseline_{map_name}"
        run_dir.mkdir(exist_ok=True)
        metrics = train_one(
            model, tokenizer,
            make_dataset(train_rows, tokenizer, cfg["max_length"]),
            make_dataset(eval_rows, tokenizer, cfg["max_length"]),
            cfg, run_dir,
        )
        results.append({"arm": "baseline_independent", "map": map_name, **metrics})
        del model
        torch.cuda.empty_cache()

    # Arm B: one adapter accumulates transfer from ceramics through every map.
    model = new_model(cfg)
    for map_name in cfg["maps"]:
        train_rows = [r for r in rows if r["map"] == map_name and r["split"] == "train"]
        eval_rows = [r for r in rows if r["map"] == map_name and r["split"] == "eval"]
        run_dir = out_root / f"curriculum_{map_name}"
        run_dir.mkdir(exist_ok=True)
        metrics = train_one(
            model, tokenizer,
            make_dataset(train_rows, tokenizer, cfg["max_length"]),
            make_dataset(eval_rows, tokenizer, cfg["max_length"]),
            cfg, run_dir,
        )
        results.append({"arm": "ciaas_curriculum", "map": map_name, **metrics})

    result_path = out_root / "benchmark_results.csv"
    pd.DataFrame(results).to_csv(result_path, index=False)
    print(pd.DataFrame(results).to_string(index=False))
    print(f"\nSaved: {result_path}")


if __name__ == "__main__":
    main()

