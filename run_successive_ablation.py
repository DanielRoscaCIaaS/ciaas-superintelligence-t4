from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
PROJECT = "CIaaS Superintelligence — Civilizational Infrastructure as a Service for Superintelligence Future"
LAYERS = (
    ("ceramic_22x22", "paired_ceramic_benchmark.py", ROOT / "outputs" / "ciaas_superintelligence_22x22" / "paired_results.csv", []),
    ("slow_food_22", "paired_slow_food_benchmark.py", ROOT / "outputs" / "slow_food_22_ro_cn_us_v2" / "paired_results.csv", ["--allow-provisional"]),
    ("linguistic_triads_22", "paired_linguistic_benchmark.py", ROOT / "outputs" / "linguistic_triads_22_v0" / "paired_results.csv", ["--allow-provisional"]),
)


def run_checked(command: list[str]) -> None:
    print("\n$", " ".join(command), flush=True)
    subprocess.run(command, cwd=ROOT, check=True)


def summarize(results: pd.DataFrame) -> dict:
    by_arm = results.set_index("arm")
    baseline, ciaas = by_arm.loc["baseline_flat"], by_arm.loc["ciaas_dsl"]
    energy_delta = float(baseline.energy_wh_total - ciaas.energy_wh_total)
    energy_pct = (energy_delta / float(baseline.energy_wh_total) * 100.0) if baseline.energy_wh_total else 0.0
    test_loss_delta = float(baseline.test_loss - ciaas.test_loss)
    return {
        "baseline_energy_wh": float(baseline.energy_wh_total),
        "ciaas_energy_wh": float(ciaas.energy_wh_total),
        "energy_saving_wh": energy_delta,
        "energy_saving_percent": energy_pct,
        "baseline_test_loss": float(baseline.test_loss),
        "ciaas_test_loss": float(ciaas.test_loss),
        "test_loss_improvement": test_loss_delta,
        "passes_minimal_joint_criterion": bool(energy_delta > 0 and test_loss_delta >= 0),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=PROJECT)
    parser.add_argument("--smoke", action="store_true", help="Use config_smoke.yaml for pipeline validation.")
    parser.add_argument("--start-at", choices=[x[0] for x in LAYERS], default=LAYERS[0][0])
    args = parser.parse_args()
    config = ROOT / ("config_smoke.yaml" if args.smoke else "config.yaml")
    start = False
    summaries = []
    for layer, script, result_path, flags in LAYERS:
        if layer == args.start_at:
            start = True
        if not start:
            continue
        run_checked([sys.executable, str(ROOT / script), "--config", str(config), *flags])
        if not result_path.exists():
            raise FileNotFoundError(f"Missing result file for {layer}: {result_path}")
        result = summarize(pd.read_csv(result_path))
        result["layer"] = layer
        summaries.append(result)

    output = ROOT / "outputs" / "successive_ablation"
    output.mkdir(parents=True, exist_ok=True)
    frame = pd.DataFrame(summaries)
    frame.to_csv(output / "successive_ablation_summary.csv", index=False)
    manifest = {
        "project": PROJECT,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "mode": "smoke" if args.smoke else "study",
        "layer_order": [item["layer"] for item in summaries],
        "claim_boundary": "A single run is pipeline evidence only. Scientific claims require repeated seeds, primary-source release gates, uncertainty intervals and independent replication.",
    }
    (output / "run_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("\n", frame.to_string(index=False), sep="")


if __name__ == "__main__":
    main()
