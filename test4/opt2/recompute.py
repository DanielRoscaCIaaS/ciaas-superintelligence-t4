#!/usr/bin/env python3
"""Recompute Opt2 from the four original notebook compact telemetry exports."""
import argparse, json, statistics, hashlib
from pathlib import Path
NAMES=('colab-0','colab-1','kaggle-0','kaggle-1')
ARMS=('B0','B1','B4','share2','share3','shuffle2','shuffle3','skip2','skip3')
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--evidence',type=Path,default=Path(__file__).parent/'evidence')
    args=parser.parse_args()
    files={n:args.evidence/(n+'.json') for n in NAMES}
    d={n:json.loads(f.read_text()) for n,f in files.items()}
    for n,block in d.items():
        assert set(block)==set(ARMS)
        for tag,(gross,reset,rows) in block.items():
            assert 0<reset<gross and len(rows)==3
            for mask,curve,last in rows:
                assert len(mask)==len(curve)==40 and set(mask)<=set('01') and len(last)==5
    results={}
    for tag in ARMS:
        blocks=[d[n][tag] for n in NAMES]
        gross=sum(x[0] for x in blocks); reset=sum(x[1] for x in blocks)
        rows=[r for x in blocks for r in x[2]]
        acc,loss,_,rep,steps=map(statistics.mean,zip(*(r[2] for r in rows)))
        joint=[]
        for i in range(2):
            c,k=d['colab-'+str(i)][tag][2],d['kaggle-'+str(i)][tag][2]
            for (m,a,_),(n,b,_) in zip(c,k):
                hit=''.join('1' if x==y=='1' else '0' for x,y in zip(m,n)).find('111')
                joint.append((a[hit+2]+b[hit+2])/1e9 if hit>=0 else None)
        results[tag]=dict(gross_gpu_wh=gross,reset_excluded_gpu_wh=gross-reset,
          joint_sustained_gpu_wh=sum(joint) if None not in joint else None,
          final_accuracy=acc,final_loss=loss,local_updates=steps,
          exact_pair_repeat_fraction=rep/(steps*64))
    def reduction(a,b,field):return 100*(1-results[a][field]/results[b][field])
    comparisons={f'{a}_vs_{b}':{f:reduction(a,b,f) for f in ('gross_gpu_wh','reset_excluded_gpu_wh','joint_sustained_gpu_wh')} for a,b in [('share3','B0'),('skip3','B0'),('share3','skip3'),('share3','shuffle3')]}
    assert round(comparisons['share3_vs_B0']['gross_gpu_wh'],2)==54.23
    print(json.dumps(dict(status='EXPLORATORY_PHYSICAL_GPU_PILOT_NOT_INDEPENDENT_VALIDATION',
     evidence_sha256={n:hashlib.sha256(f.read_bytes()).hexdigest() for n,f in files.items()},
     physical_nodes=2,orders_per_node=2,reset_seeds=[3001,3002,3003],arms=results,
     node_arm_order_cycles=108,comparisons_pct=comparisons),indent=2))
if __name__=='__main__':main()
