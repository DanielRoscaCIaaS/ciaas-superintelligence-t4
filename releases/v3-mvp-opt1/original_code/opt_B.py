import json,torch,time,hashlib,random,threading,os,math,zipfile,statistics as st
import torch.nn as nn
import torch.nn.functional as F
import pynvml as nv
from pathlib import Path
nv.nvmlInit()
h=nv.nvmlDeviceGetHandleByIndex(0)
assert 'T4' in torch.cuda.get_device_name(0) and nv.nvmlDeviceGetCount()==1
raw=Path('payload.json').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='550943a462a649926481feb783a9d5e1b91980bb742f8dd0b76c5b7a834802d7'
data=json.loads(raw)
out=Path('opt1');out.mkdir(exist_ok=True)
def write(p,x):
 b=json.dumps(x).encode();f=out/p;t=f.with_suffix('.tmp');t.write_bytes(b);os.replace(t,f);assert f.read_bytes()==b
write('environment.json',[torch.__version__,torch.cuda.get_device_name(0),str(nv.nvmlDeviceGetUUID(h)),str(nv.nvmlSystemGetDriverVersion()),torch.version.cuda])
# UTF8 byte bigram sketch plus fixed eight categorical slots. No routing metadata in features.
def features(seed):
 vectors=[];pairs=[[] for _ in range(6)];budget=[0]*4
 for n,(c,e,steps) in enumerate(data):
  ids=[];perm=random.Random(seed*10000+n).sample(range(8),8)
  for t,b in steps:
   v=[0.]*512;z=t.lower().encode()
   for l,r in zip(z,z[1:]):v[(l*257+r)%512]+=1
   norm=max(1,sum(x*x for x in v)**.5);v=[x/norm for x in v]
   order=[j for j in perm if b[j]>=0];it=iter(order)
   rand=[-1 if x<0 else b[next(it)] for x in b]
   assert sorted(rand)==sorted(b)
   a=[]
   for j,slots in enumerate([[2]*8,b,rand,[3]*8]):
    code=[0.]*40
    for k,x in enumerate(slots):code[5*k+(4 if b[k]<0 else x)]=0.2
    a.append(v+code);budget[j]+=len(z)+len(slots)
   ids.append(len(vectors));vectors.append(a)
  pairs[c+3*e].append([(i,j) for i in ids for j in ids if i<j])
 assert len(set(budget))==1
 assert budget==[274492]*4
 return torch.tensor(vectors,device='cuda').transpose(0,1).contiguous(),pairs
def net(seed):
 torch.manual_seed(seed)
 return nn.Sequential(nn.Linear(552,192),nn.GELU(),nn.Linear(192,64),nn.GELU(),nn.Linear(64,1)).cuda()
def sample(pool,g,k=64):
 return [g.choice(g.choice(pool)) for _ in range(k)]
def score(m,x,p):
 idx=torch.as_tensor(p,device='cuda');a=m(x[idx]).squeeze(-1)
 return a[:,1]-a[:,0]
def update(m,opt,x,p):
 loss=F.softplus(-score(m,x,p)).mean()
 opt.zero_grad(set_to_none=True);loss.backward();opt.step()
def evaluate(ms,x,pool):
 with torch.no_grad():
  rows=[]
  for m in ms:
   for country in pool:
    idx=[p for rec in country for p in rec];pred=score(m,x,idx)
    vals=torch.stack([(pred>0).float()+.5*(pred==0).float(),F.softplus(-pred)],1)
    rows.extend([v.mean(0) for v in vals.split([len(rec) for rec in country])])
  return torch.stack(rows).mean(0).tolist()
def meter(stop,log):
 while not stop.is_set():
  log.append([time.monotonic(),nv.nvmlDeviceGetPowerUsage(h)])
  stop.wait(.1)
def energy(log):
 return sum((b[0]-a[0])*(a[1]+b[1])/7200000 for a,b in zip(log,log[1:]))
def run(seed,arm,X,P):
 name=str(seed)+'-'+arm
 if (out/(name+'.json')).exists():return json.loads((out/(name+'.json')).read_bytes())
 B=arm.startswith('B');collab=arm=='B5';x=X[1 if B else int(arm[1])-1]
 ms=[net(seed+i) for i in range(3 if B else 1)]
 opts=[torch.optim.AdamW(m.parameters(),lr=.001) for m in ms]
 rng=[random.Random(seed*10+i) for i in range(len(ms))]
 log=[];stop=threading.Event();th=threading.Thread(target=meter,args=(stop,log),daemon=True)
 torch.cuda.synchronize();th.start();curve=[];messages=[]
 try:
  for step in range(1,1001):
   for j,(m,opt,g) in enumerate(zip(ms,opts,rng)):
    if collab and step%4==0:
     # Ordered P-only messages from a different training node. No remote text.
     sender=(j+1+(step//4)%2)%3
     pairs=sample(P[sender],g)
     payload=json.dumps(x[torch.tensor(pairs,device='cuda')][:,:,512:].cpu().tolist()).encode()
     messages.append([step,sender,j,len(payload),hashlib.sha256(payload).hexdigest()])
     replay=F.pad(torch.tensor(json.loads(payload),device='cuda'),(512,0)).reshape(-1,552)
     update(m,opt,replay,[(2*k,2*k+1) for k in range(len(pairs))])
    else:
     pairs=sample(P[j],g) if collab else [g.choice(g.choice(g.choice(P[:3]))) for _ in range(64)]
     update(m,opt,x,pairs)
   if step%25==0:
    acc,loss=evaluate(ms,x,P[3:]);torch.cuda.synchronize()
    snap=log.copy()+[[time.monotonic(),nv.nvmlDeviceGetPowerUsage(h)]]
    curve.append([step,acc,loss,energy(snap),snap[-1][0]-snap[0][0]])
 finally:
  stop.set();th.join()
 log.append([time.monotonic(),nv.nvmlDeviceGetPowerUsage(h)])
 gap=max(b[0]-a[0] for a,b in zip(log,log[1:]))
 result=dict(arm=arm,seed=seed,wh=energy(log),gap=gap,samples=len(log),target=next((v for v in curve if v[1]>=.65 and v[2]<=.68),None),final=curve[-1],curve=curve)
 write(name+'-nvml.json',log);write(name+'-messages.json',messages)
 torch.save([m.state_dict() for m in ms],out/(name+'.pt'))
 write(name+'.json',result);print(name,{k:v for k,v in result.items() if k!='curve'},flush=True)
 return result

import fcntl,sys,contextlib
lock=open(out/'exclusive.lock','w');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
def read(p):return json.loads(p.read_bytes())
def verify(key):
 p=out/(key+'.json');sig=out/(key+'.sha256')
 if not sig.exists():return False
 assert sha(p)==sig.read_text();return True
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def commit(key,o):
 write(key+'.json',o);p=out/(key+'.json');s=out/(key+'.sha256');temp=s.with_suffix('.part');temp.write_text(sha(p));os.replace(temp,s);assert verify(key)
def point():return [time.monotonic(),nv.nvmlDeviceGetPowerUsage(h)]
@contextlib.contextmanager
def measured(log):
 torch.cuda.synchronize();stop=threading.Event();th=threading.Thread(target=meter,args=(stop,log),daemon=True);th.start()
 while not log:time.sleep(.0001)
 try:yield
 finally:
  torch.cuda.synchronize();stop.set();th.join();log.append(point())
  assert all(t[0]>s[0] and 0<s[1]<150000 for s,t in zip(log,log[1:]))
def trial(seed,x,P):
 m=net(seed);o=torch.optim.AdamW(m.parameters(),lr=.001);g=random.Random(seed);curve=[]
 for step in range(1,1001):
  pairs=[g.choice(g.choice(g.choice(P[:3]))) for _ in range(64)]
  update(m,o,x,pairs)
  if step%25==0:
   acc,loss=evaluate([m],x,P[3:]);curve.append([step,acc,loss])
   if acc>=.65 and loss<=.68:break
 return [seed,curve,acc>=.65 and loss<=.68]
def pack(name):
 path=Path(name+'.zip');tmp=path.with_suffix('.part')
 with zipfile.ZipFile(tmp,'w',8) as z:
  for p in list(out.glob('*.json'))+list(out.glob('*.sha256'))+list(Path('.').glob('opt_*.py'))+[Path('run_mvp.py'),Path('payload.json')]:z.write(p)
 with zipfile.ZipFile(tmp) as z:assert z.testzip() is None
 os.replace(tmp,path);print('SAVED',name,sha(path),flush=True)
def warm():
 X,P=features(41);m=net(41);o=torch.optim.AdamW(m.parameters());g=random.Random(41)
 for _ in range(100):update(m,o,X[0],sample(P[0],g))
 torch.cuda.synchronize()

# Paired GPU phase accounting via interpolation on a continuous power trace.
import bisect
from collections import defaultdict
def profile(seed,arm,X,P):
 key=f'{arm}-{seed}'
 if verify(key):return
 ms=[net(seed+i) for i in range(3)];opts=[torch.optim.AdamW(m.parameters(),lr=.001) for m in ms];rng=[random.Random(seed+i) for i in range(3)]
 x=X[1];log=[];stamps=[];messages=[];curve=[];seen=[set() for _ in ms];duplicate=total=0;buffers={}
 def stamp(label):
  torch.cuda.synchronize();stamps.append((time.monotonic(),label))
 with measured(log):
  stamp('startup')
  for step in range(1,1001):
   for j,(m,o,g) in enumerate(zip(ms,opts,rng)):
    if arm!='B1p' and step%4==0:
     sender=(j+1+(step//4)%2)%3
     if arm=='B5p':
      pairs=sample(P[sender],g);keys=[tuple(t) for t in pairs];blk=x[torch.tensor(pairs,device='cuda')][:,:,512:];payload=json.dumps(blk.cpu().tolist()).encode();stamp('encoding')
      messages.append((step,sender,j,len(payload),hashlib.sha256(payload).hexdigest()));recv=json.loads(payload);stamp('transfer_decode')
      replay=F.pad(torch.tensor(recv,device='cuda'),(512,0)).reshape(-1,552)
     else:
      # Reuse one deduplicated sender bank, including compressed text context and P codes.
      if sender not in buffers:
       bank={}
       for rec in P[sender]:
        for a,b in rec:
         sig=tuple(Xcpu[a]+Xcpu[b])
         if sig not in bank:bank[sig]=(a,b)
       ids=list(bank.values());buf=x[torch.tensor(ids,device='cuda')].half().cpu().contiguous().numpy().tobytes();stamp('encoding')
       messages.append((step,sender,j,len(buf),hashlib.sha256(buf).hexdigest()));buffers[sender]=(ids,torch.frombuffer(bytearray(buf),dtype=torch.float16).reshape(-1,2,552).float().cuda());stamp('transfer_decode')
      ids,bank=buffers[sender];ix=g.choices(range(len(ids)),k=64);keys=[ids[k] for k in ix];replay=bank[ix].reshape(-1,552);stamp('cache_lookup')
     for pair in keys:
      total+=1;duplicate+=pair in seen[j];seen[j].add(pair)
     update(m,o,replay,[(2*k,2*k+1) for k in range(64)]);stamp('integration')
    else:
     pairs=sample(P[j],g) if arm!='B1p' else [g.choice(g.choice(g.choice(P[:3]))) for _ in range(64)]
     update(m,o,x,pairs);stamp('post' if arm!='B1p' and step>4 and step%4==1 else 'local')
   if step%25==0:
    acc,loss=evaluate(ms,x,P[3:]);stamp('eval');curve.append([step,acc,loss,stamps[-1][0]])
 times=[t for t,w in log];sums=[0.]
 for a,b in zip(log,log[1:]):sums.append(sums[-1]+energy([a,b]))
 def integ(t):
  k=max(0,min(len(log)-2,bisect.bisect_right(times,t)-1));a,b=log[k:k+2];w=a[1]+(b[1]-a[1])*(t-a[0])/(b[0]-a[0]);return sums[k]+energy([a,[t,w]])
 last=times[0];wh=defaultdict(float);dur=defaultdict(float)
 for t,label in stamps+[(times[-1],'end')]:
  wh[label]+=integ(t)-integ(last);dur[label]+=t-last;last=t
 for v in curve:v.append(integ(v[-1]))
 assert abs(sum(wh.values())-energy(log))<1e-8
 result=dict(arm=arm,seed=seed,wh=energy(log),phases=dict(wh),seconds=dict(dur),log=log,stamps=stamps,messages=messages,duplicates=duplicate,total=total,curve=curve,target=next((v for v in curve if v[1]>=.65 and v[2]<=.68),None))
 commit(key,result);print('DIST',key,round(result['wh'],6),round(acc,5),round(loss,5),duplicate,total,flush=True)
warm()
for seed in [41,42,43]:
 X,P=features(seed);Xcpu=X[1,:,512:].cpu().tolist();arms=['B1p','B5p','B6'];idx=seed-41
 for arm in arms[idx:]+arms[:idx]:profile(seed,arm,X,P)
 pack('optB')
