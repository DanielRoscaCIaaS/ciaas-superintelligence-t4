from pathlib import Path as P
import os,json,re,time,hashlib,collections,msvcrt,unicodedata,random
D=P(__file__).resolve().parent
os.chdir(D.parent)
lock=open(D/'writer.lock','a+b')
msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
start=time.perf_counter()
sha=lambda b:hashlib.sha256(b).hexdigest()
enc=lambda x:json.dumps(x,ensure_ascii=False,sort_keys=True).encode()
load=lambda f:json.loads(P(f).read_bytes())
def save(name,obj):
 p=D/name;b=enc(obj)
 if not p.exists():
  tmp=p.with_suffix('.part')
  with tmp.open('wb') as f:f.write(b);f.flush();os.fsync(f.fileno())
  assert tmp.read_bytes()==b
  os.replace(tmp,p)
 assert p.read_bytes()==b and load(p)==obj
 return sha(b)

m=load(D/'stage1.json');docs={}
for f,h in m['files'].items():
 assert sha((D/f).read_bytes())==h
 if f.startswith('batch'):
  rows=load(D/f);assert not docs.keys()&rows.keys();docs.update(rows)
assert len(docs)==490
q={a['record_id']:a for a in map(json.loads,open('queue.jsonl','rb')) if a['record_id'] in docs}
src={i:a['source']['title'] for i,a in q.items()}

parent={i:i for i in docs}
def root(i):
 while parent[i]!=i:i=parent[i]
 return i
def link(ids):
 ids=sorted(set(ids)&docs.keys())
 for i in ids[1:]:parent[root(i)]=root(ids[0])
for g in load('audit92-03-families.json')['screen_components']:link(g)
for ns in [[17,157],[42,43,44,45,46],[72,73],[69,70,71,72,73,74,75,76,77],[3,53,54,55,56,57],[1,2,3,5,6],[89,*range(90,103)],[78,*range(105,126)],[129,130,131,132,133,134],[135,136,137,138,139],[165,166,167],[158,159],[142,143,144,145],[126,127,128],[81,82,83,84,85,86,87,88]]:
 link(['RO-KN1842-%03d'%n for n in ns])
for c,patterns in {'US':['pudding','apple','almond','ice-cream','cake','anchovy','mead','charlotte','macaroni|maccaroni','toast','pie$|pie-','beef','custard','icing','bread','egg','sauce','filling','jumbles','lemon','rice','chocolate','trifle','sandwich'], 'CN':['chop-s|chop-with|chop-so','noodle|mein','foo-','fried-rice|steamed-rice|cooking-rice','gravy|primary-soup','cheese','roast','cured-pork','salad','rice','chicken','duck','beef','soup','pork','egg','shrimp','pigeon|squab','lobster','fish','pudding','cake','oyster','lamb']}.items():
 for rx in patterns:link([i for i in docs if i.startswith(c) and re.search(rx,i)])
# Failed or unverified adjudications are entirely masked, including negatives.
dec=load(D/'decisions.json')
audit=[]
for x in dec:
 if x['status'] in ['unknown','isolated']:continue
 i=x['id'];j=x['step'];s=q[i]['steps'][j-1]['source_evidence']
 assert all(v['quote'] in s for v in x['evidence'].values())
 t,ps,missing=docs[i][j-1]
 # Second documentary reading: no inferred boundary from time, no inferred preservation, missing figures.
 accept=x['index'] in [3,15,30,31,36,47,50,52,62,63,64,92,105]
 if not accept:
  if x['p'] in ps:ps.remove(x['p'])
  missing.append(x['p'])
 audit.append([x['index'],sha(s.encode()),'retain' if accept else 'mask'])
assert len(audit)==80
seen=collections.defaultdict(list)
for i,steps in docs.items():
 for s in steps:
  s[0]=re.sub(r'\[?№\s*\d+\.?\]?|(?i:\b(?:page|receipt no\.?)\s*\d+)|https?://\S+','_',s[0])
  seen[' '.join(s[0].lower().split())].append(i)
for ids in seen.values():link(ids)
groups=collections.defaultdict(list)
for i in docs:groups[root(i)].append(i)
print([(c,sorted([len(g) for g in groups.values() if g[0].startswith(c)],reverse=True)[:6]) for c in ['RO','CN','US']])
fixed=set(load('r5-plan.json')['groups']['calibration'])
for g in groups.values():
 if len(g)>40 or fixed.intersection(g) or len({i[:2] for i in g})>1:continue
 if g[0][:2]!='RO':print(g)
ev={'CN':[3,6,34,37,39,44,54,106,124,149,162,164],'RO':[80,129,130,131,132,133,134,158,159,165,166,167],'US':[12,14,40,58,59,61,64,65,103,114,126,127]}
test={i for i in docs if int(i[-3:] if i.startswith('RO') else i[3:6]) in ev[i[:2]]}
assert len(test)==36 and not test&fixed
for g in groups.values():assert not set(g)&test or set(g)<=test,g
for g in load('audit92-03-families.json')['screen_components']:
 assert not test&set(g) or set(g)&docs.keys()<=test
a=[];index=[];tokens=0
for i,steps in sorted(docs.items()):
 out=[]
 for t,p,h in steps:
  assert i not in t and src[i] not in t
  bits=[-1 if 'P'+str(j) in h else int('P'+str(j) in p) for j in range(1,9)]
  tokens+=len(t.encode())+8
  out.append([t,bits])
 a.append([['RO','CN','US'].index(i[:2]),int(i in test),out]);index.append(i)
print(tokens,collections.Counter((c,f) for c,f,_ in a))
manifest=dict(data=save('payload.json',a),index=save('routing.json',index),review=save('review2.json',audit),clusters=save('linked.json',list(groups.values())),tokens=tokens,rule='MVP recipe and linked-group separation. V3 confirmatory source separation remains mandatory. Country-balanced sampling and macro scoring. No equivalence labels.',masked=sum(b==-1 for c,f,v in a for t,bs in v for b in bs))
save('freeze.json',manifest);print(manifest)
