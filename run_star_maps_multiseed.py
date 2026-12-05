from __future__ import annotations
import math, subprocess, sys
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parent
SEEDS=[42,137,314,2025,8675309]

def main():
    out=ROOT/"outputs"/"star_maps_test_2"; out.mkdir(parents=True,exist_ok=True)
    for seed in SEEDS: subprocess.run([sys.executable,str(ROOT/"paired_star_maps_benchmark.py"),"--seed",str(seed)],cwd=ROOT,check=True)
    raw=pd.concat([pd.read_csv(out/f"results_seed_{s}.csv") for s in SEEDS],ignore_index=True); raw.to_csv(out/"all_seed_results.csv",index=False)
    rows=[]; t=2.776
    for arm,g in raw.groupby("arm",sort=False):
        row={"arm":arm,"n_seeds":len(g)}
        for metric in ("energy_kwh_total","energy_wh_total","test_loss"):
            mean=float(g[metric].mean()); sd=float(g[metric].std(ddof=1)); half=t*sd/math.sqrt(len(g))
            row.update({f"{metric}_mean":mean,f"{metric}_sd":sd,f"{metric}_ci95_low":mean-half,f"{metric}_ci95_high":mean+half})
        rows.append(row)
    agg=pd.DataFrame(rows); agg.to_csv(out/"aggregate_statistics.csv",index=False)

    # Paired contrasts isolate the structured prior against both required controls.
    wide=raw.pivot(index="seed",columns="arm",values=["energy_kwh_total","energy_wh_total","test_loss"])
    contrasts=[]
    for control in ("baseline_flat","scrambled_prior"):
        for seed in wide.index:
            control_kwh=float(wide.loc[seed,("energy_kwh_total",control)])
            structured_kwh=float(wide.loc[seed,("energy_kwh_total","ciaas_dsl")])
            control_loss=float(wide.loc[seed,("test_loss",control)])
            structured_loss=float(wide.loc[seed,("test_loss","ciaas_dsl")])
            saving=(control_kwh-structured_kwh)/control_kwh*100.0
            improvement=control_loss-structured_loss
            contrasts.append({
                "seed":seed,
                "comparison":f"ciaas_dsl_vs_{control}",
                "energy_saving_percent":saving,
                "test_loss_improvement":improvement,
                "joint_success":bool(saving>0 and improvement>0),
            })
    paired=pd.DataFrame(contrasts)
    paired.to_csv(out/"paired_contrasts_by_seed.csv",index=False)
    summary=[]
    for comparison,g in paired.groupby("comparison",sort=False):
        row={"comparison":comparison,"n_seeds":len(g),"joint_success_rate":float(g["joint_success"].mean())}
        for metric in ("energy_saving_percent","test_loss_improvement"):
            mean=float(g[metric].mean()); sd=float(g[metric].std(ddof=1)); half=t*sd/math.sqrt(len(g))
            row.update({f"{metric}_mean":mean,f"{metric}_sd":sd,f"{metric}_ci95_low":mean-half,f"{metric}_ci95_high":mean+half})
        summary.append(row)
    paired_summary=pd.DataFrame(summary)
    paired_summary.to_csv(out/"paired_contrasts_summary.csv",index=False)
    print(agg.to_string(index=False)); print(); print(paired_summary.to_string(index=False))

if __name__=="__main__": main()

