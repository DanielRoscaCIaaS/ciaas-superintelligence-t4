"""CPU-only verification. Run with Python 3.10+ without a GPU."""
from pathlib import Path
import json,hashlib,statistics,os,csv,math
os.chdir(Path(__file__).resolve().parent)
def read(p):return json.loads(Path(p).read_bytes())
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
if not __debug__:raise RuntimeError('Assertions required')
for line in Path('SHA256SUMS').read_text().splitlines():
 h,p=line.split('  ',1);assert digest(p)==h,p
part=read('partitions490.json');data=read('features490.json')
assert len(part)==len(data)==490 and len({r['id'] for r in part})==490
assert len(read('provenance501.json'))==501
assert sum(len(s) for c,e,s in data)==2736
assert sum(t[0]+8 for c,e,s in data for t,b in s)==274492
assert all(sum(e for c,e,s in data if c==k)==12 for k in range(3))
split={r['id']:r['partition'] for r in part}
assert all(len({split[i] for i in g})==1 for g in read('linked.json'))
assert all((c,e,len(s))==(['RO','CN','US'].index(r['country']),int(r['partition']=='evaluation'),r['steps']) for r,(c,e,s) in zip(part,data))
def trace(tr,wh):
 assert all(0<w<150000 for t,w in tr)
 assert all(b[0]>a[0] for a,b in zip(tr,tr[1:]))
 assert abs(sum((b[0]-a[0])*(a[1]+b[1])/7200000 for a,b in zip(tr,tr[1:]))-wh)<1e-10
def hit(curve):return next((v for v in curve if v[1]>=.65 and v[2]<=.68),None)
for s in [41,42,43]:
 for a in ['A1','A2','A3','A4','B1','B5']:
  k=f'results/{s}-{a}';v=read(k+'.json')
  assert len(v['curve'])==40 and hit(v['curve'])==v['target']
  trace(read(k+'-nvml.json'),v['wh'])
 for a in ['B1p','B5p','B6']:
  k=f'opt1/{a}-{s}';v=read(k+'.json')
  assert digest(k+'.json')==Path(k+'.sha256').read_text()
  assert hit(v['curve'])==v['target'] and len(v['curve'])==40
  trace(v['log'],v['wh']);assert abs(sum(v['phases'].values())-v['wh'])<1e-8
energy={}
for a in ['A1','A2','A3','A4']:
 seeds=[];energy[a]=[]
 for j in range(8):
  k=f'opt1/{a}-{j}';v=read(k+'.json')
  assert digest(k+'.json')==Path(k+'.sha256').read_text()
  trace(v['log'],v['wh']);energy[a].append(v['wh'])
  for s,c,ok in v['rows']:
   assert ok and hit(c)==c[-1]
   seeds.append(s)
 assert seeds==list(range(1001,1129))
for a in ['A1','A3','A4']:
 x=energy[a];y=energy['A2'];r=[100*(1-b/u) for u,b in zip(x,y)]
 m=statistics.mean(r);h=2.364624*statistics.stdev(r)/math.sqrt(8)
 print(a,'vs A2, ratio saving %, paired % and 95% CI:',100*(1-sum(y)/sum(x)),m,(m-h,m+h))
hist=[float(r['energy_saving_percent']) for r in csv.DictReader(open('history/all_seed_results.csv')) if r['layer']=='slow_food_22']
assert len(hist)==5 and abs(statistics.mean(hist)-24.4575832)<1e-6
print('PASS: 490 records, 18 originals, 512 threshold trials, 9 distributed profiles')
