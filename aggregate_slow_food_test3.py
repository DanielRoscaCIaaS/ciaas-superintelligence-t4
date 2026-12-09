from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd


ARMS = ["baseline", "ciaas_semantic", "ciaas_scrambled"]


def ci95(values: pd.Series) -> tuple[float, float]:
    values = values.dropna().astype(float)
    if len(values) < 2:
        return (np.nan, np.nan)
    margin = 1.96 * values.std(ddof=1) / np.sqrt(len(values))
    return (values.mean() - margin, values.mean() + margin)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-root", type=Path, required=True)
    args = parser.parse_args()

    frames = []
    for shard in range(3):
        path = args.output_root / f"slow_food_test3_shard_{shard}" / "all_results.csv"
        if not path.exists():
            raise SystemExit(f"Missing completed shard: {path}")
        frame = pd.read_csv(path)
        frame["shard"] = shard
        frames.append(frame)

    runs = pd.concat(frames, ignore_index=True)
    expected = {(seed, arm) for seed in runs.seed.unique() for arm in ARMS}
    observed = set(zip(runs.seed.astype(int), runs.arm))
    if len(runs) != 90 or runs.seed.nunique() != 30 or observed != expected:
        raise SystemExit(
            f"Incomplete Test 3: {len(runs)} runs, {runs.seed.nunique()} seeds, "
            f"{len(expected - observed)} missing seed/arm pairs"
        )
    if runs.gpu_uuid.nunique() < 3:
        raise SystemExit("Test 3 requires at least three distinct T4 GPU UUIDs")

    aggregate_rows = []
    for arm, group in runs.groupby("arm"):
        energy_low, energy_high = ci95(group.energy_to_target_wh)
        loss_low, loss_high = ci95(group.test_loss)
        aggregate_rows.append(
            {
                "arm": arm,
                "n_seeds": group.seed.nunique(),
                "target_reach_rate": group.reached_target.mean(),
                "energy_to_target_wh_mean": group.energy_to_target_wh.mean(),
                "energy_to_target_wh_sd": group.energy_to_target_wh.std(ddof=1),
                "energy_to_target_wh_ci95_low": energy_low,
                "energy_to_target_wh_ci95_high": energy_high,
                "test_loss_mean": group.test_loss.mean(),
                "test_loss_sd": group.test_loss.std(ddof=1),
                "test_loss_ci95_low": loss_low,
                "test_loss_ci95_high": loss_high,
                "measurement_sufficient_rate": group.measurement_sufficient.mean(),
            }
        )

    args.output_root.mkdir(parents=True, exist_ok=True)
    runs.to_csv(args.output_root / "slow_food_test3_all_90_runs.csv", index=False)
    aggregate = pd.DataFrame(aggregate_rows)
    aggregate.to_csv(args.output_root / "slow_food_test3_aggregate.csv", index=False)
    wide = runs.pivot(index="seed", columns="arm", values=["energy_to_target_wh", "test_loss"])
    contrasts = []
    for control in ["baseline", "ciaas_scrambled"]:
        energy_control = wide[("energy_to_target_wh", control)]
        energy_semantic = wide[("energy_to_target_wh", "ciaas_semantic")]
        loss_control = wide[("test_loss", control)]
        loss_semantic = wide[("test_loss", "ciaas_semantic")]
        saving_wh = energy_control - energy_semantic
        saving_pct = 100 * saving_wh / energy_control
        loss_gain = loss_control - loss_semantic
        saving_low, saving_high = ci95(saving_wh)
        pct_low, pct_high = ci95(saving_pct)
        loss_low, loss_high = ci95(loss_gain)
        contrasts.append({
            "comparison": f"ciaas_semantic_vs_{control}",
            "n_seeds": int(saving_wh.notna().sum()),
            "energy_saving_wh_mean": saving_wh.mean(),
            "energy_saving_wh_sd": saving_wh.std(ddof=1),
            "energy_saving_wh_ci95_low": saving_low,
            "energy_saving_wh_ci95_high": saving_high,
            "energy_saving_percent_mean": saving_pct.mean(),
            "energy_saving_percent_ci95_low": pct_low,
            "energy_saving_percent_ci95_high": pct_high,
            "test_loss_improvement_mean": loss_gain.mean(),
            "test_loss_improvement_ci95_low": loss_low,
            "test_loss_improvement_ci95_high": loss_high,
        })
    pd.DataFrame(contrasts).to_csv(
        args.output_root / "slow_food_test3_paired_contrasts.csv", index=False
    )
    summary = {
        "status": "complete_internal_replication",
        "runs": 90,
        "seeds": 30,
        "arms": ARMS,
        "distinct_gpu_uuids": int(runs.gpu_uuid.nunique()),
        "external_replication_still_required": True,
    }
    (args.output_root / "slow_food_test3_completion.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(aggregate.to_string(index=False))


if __name__ == "__main__":
    main()
