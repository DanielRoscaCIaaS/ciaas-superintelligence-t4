from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parent
DEFAULT_SEEDS = [42, 137, 314, 2025, 8675309]
LAYER_OUTPUTS = {
    "ceramic_22x22": ROOT / "outputs" / "ciaas_superintelligence_22x22",
    "slow_food_22": ROOT / "outputs" / "slow_food_22_ro_cn_us_v2",
    "linguistic_triads_22": ROOT / "outputs" / "linguistic_triads_22_v0",
}


def run(command: list[str]) -> None:
    print("\n$", " ".join(command), flush=True)
    subprocess.run(command, cwd=ROOT, check=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", nargs="+", type=int, default=DEFAULT_SEEDS)
    args = parser.parse_args()
    seeds = list(dict.fromkeys(args.seeds))
    if len(seeds) < 5:
        raise SystemExit("Scientific minimum requires at least five distinct seeds.")

    base = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    root_out = ROOT / "outputs" / "multiseed_ablation"
    root_out.mkdir(parents=True, exist_ok=True)
    rows: list[pd.DataFrame] = []

    for seed in seeds:
        config = dict(base)
        config["seed"] = seed
        config_path = root_out / f"config_seed_{seed}.yaml"
        config_path.write_text(yaml.safe_dump(config, sort_keys=False, allow_unicode=True), encoding="utf-8")
        run([sys.executable, str(ROOT / "run_successive_ablation.py")]) if seed == base.get("seed") else None
        if seed != base.get("seed"):
            original = ROOT / "config.yaml"
            backup = root_out / "config_original.yaml"
            if not backup.exists():
                shutil.copy2(original, backup)
            shutil.copy2(config_path, original)
            try:
                run([sys.executable, str(ROOT / "run_successive_ablation.py")])
            finally:
                shutil.copy2(backup, original)

        summary = pd.read_csv(ROOT / "outputs" / "successive_ablation" / "successive_ablation_summary.csv")
        summary.insert(0, "seed", seed)
        rows.append(summary)
        seed_out = root_out / f"seed_{seed}"
        seed_out.mkdir(parents=True, exist_ok=True)
        summary.to_csv(seed_out / "successive_ablation_summary.csv", index=False)
        for layer, source in LAYER_OUTPUTS.items():
            target = seed_out / layer
            if target.exists():
                shutil.rmtree(target)
            shutil.copytree(source, target)

    raw = pd.concat(rows, ignore_index=True)
    raw.to_csv(root_out / "all_seed_results.csv", index=False)
    metrics = ["energy_saving_percent", "energy_saving_wh", "test_loss_improvement"]
    aggregates = []
    t_95 = 2.776  # two-sided 95% t critical value for n=5; conservative for n>5 here
    for layer, group in raw.groupby("layer", sort=False):
        row = {"layer": layer, "n_seeds": len(group)}
        for metric in metrics:
            mean = float(group[metric].mean())
            sd = float(group[metric].std(ddof=1))
            half = t_95 * sd / math.sqrt(len(group))
            row.update({f"{metric}_mean": mean, f"{metric}_sd": sd,
                        f"{metric}_ci95_low": mean - half, f"{metric}_ci95_high": mean + half})
        row["joint_criterion_pass_rate"] = float(group["passes_minimal_joint_criterion"].mean())
        row["directionally_consistent_all_seeds"] = bool(group["passes_minimal_joint_criterion"].all())
        aggregates.append(row)
    aggregate = pd.DataFrame(aggregates)
    aggregate.to_csv(root_out / "aggregate_statistics.csv", index=False)
    manifest = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "seeds": seeds,
        "gpu_required": "Tesla T4",
        "epochs": int(base["train_epochs"]),
        "claim_boundary": "Multi-seed internal evidence; independent public replication and primary-source release gates remain required.",
    }
    (root_out / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("\n", aggregate.to_string(index=False), sep="")


if __name__ == "__main__":
    main()
