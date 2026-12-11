from pathlib import Path
import json,statistics as st,hashlib,sys,os
D=Path(__file__).resolve().parent
os.chdir(D)
CI=179.17397566607005
def impact(w):
 return {'Wh':w,'gCO2e_GPU_scenario':w*CI/1000,'gCO2e_system':None}
def comp(x,y):
 assert len(x)==len(y)
 d=[a-b for a,b in zip(x,y)]
 perc=[100*(a-b)/a for a,b in zip(x,y)]
 def ci(v):
  h={3:4.302653,8:2.364624}.get(len(v))
  if not h:return None
  half=h*st.stdev(v)/len(v)**.5
  return [st.mean(v)-half,st.mean(v)+half]
 return dict(mean_saved=impact(st.mean(d)),ratio_saving_pct=100*sum(d)/sum(x),mean_paired_pct=st.mean(perc),paired_pct_ci95=ci(perc),paired_Wh_ci95=ci(d))
def report(by_arm):
 return dict(means={a:impact(st.mean(v)) for a,v in by_arm.items()},totals={a:impact(sum(v)) for a,v in by_arm.items()},comparisons={a+' minus '+b:comp(by_arm[a],by_arm[b]) for a,b in [('A1','A2'),('A3','A2'),('A4','A2'),('B1','B5'),('B1p','B5p'),('B1p','B6'),('B5p','B6')] if a in by_arm and b in by_arm})
out={'intensity_g_per_kWh':CI,'assumption':'Constant scenario from CodeCarbon 3.3.3 smoke CSV 2026-12-09 USA District of Columbia, PUE 1.0, not location of Colab. No wall, RAM, CPU or network measurement.'}
if Path('observations.txt').exists():
 obs={k:list(map(float,v)) for k,*v in (l.split() for l in Path('observations.txt').read_text().splitlines()[1:])}
 for k,j in [('fixed',0),('first_hit_rounded',3)]:
  out[k]=report({a:[obs[str(s)+'-'+a][j] for s in [41,42,43]] for a in ['A1','A2','A3','A4','B1','B5']})
if Path('opt1').exists():
 def fetch(k):
  p=Path('opt1')/(k+'.json')
  assert hashlib.sha256(p.read_bytes()).hexdigest()==p.with_suffix('.sha256').read_text()
  o=json.loads(p.read_bytes());tr=o['log']
  assert all(t[0]>s[0] and 0<s[1]<150000 for s,t in zip(tr,tr[1:]))
  assert abs(sum((b[0]-a[0])*(a[1]+b[1])/7200000 for a,b in zip(tr,tr[1:]))-o['wh'])<1e-10
  return o
 A={a:[fetch(a+'-'+str(n)) for n in range(8)] for a in ['A1','A2','A3','A4']}
 for a,blocks in A.items():
  assert [s for b in blocks for s,c,hit in b['rows']]==list(range(1001,1129))
  for b in blocks:
   for s,c,hit in b['rows']:
    assert hit and c[-1][1]>=.65 and c[-1][2]<=.68 and all(x[1]<.65 or x[2]>.68 for x in c[:-1])
 out['A_block_wh']=report({a:[b['wh'] for b in blocks] for a,blocks in A.items()})
 out['A_per_run']={a:dict(mean=impact(st.mean(b['wh'] for b in blocks)/16),mean_step_accuracy_loss=[st.mean(col) for col in zip(*(c[-1] for b in blocks for s,c,h in b['rows']))],samples=[len(b['log']) for b in blocks],block_wh=[b['wh'] for b in blocks]) for a,blocks in A.items()}
 if Path('opt1/B6-43.sha256').exists() and all(Path('opt1/'+a+'-43.sha256').exists() for a in ['B1p','B5p']):
  B={a:[fetch(a+'-'+str(n)) for n in [41,42,43]] for a in ['B1p','B5p','B6']}
  out['B_fixed']=report({a:[b['wh'] for b in rows] for a,rows in B.items()})
  out['B_detail']={a:dict(phase={k:impact(st.mean(b['phases'][k] for b in rows)) for k in rows[0]['phases']},final=[st.mean(b['curve'][-1][j] for b in rows) for j in [1,2]],duplicate=sum(b['duplicates'] for b in rows),total=sum(b['total'] for b in rows),first_hits=[impact(b['target'][-1]) if b['target'] else None for b in rows]) for a,rows in B.items()}
path=Path('carbon_summary.json')
tmp=path.with_suffix('.part');tmp.write_text(json.dumps(out,indent=2));os.replace(tmp,path)
assert json.loads(path.read_text())==out
print('CARBON_OK',list(out))
