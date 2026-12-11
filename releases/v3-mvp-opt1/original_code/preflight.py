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
test={'Chinese Cookery in the Home Kitchen','Common Sense in the Household','American Cookery'}
fold={i:'eval' if src[i] in test else 'train' for i in docs}
for g in load('audit92-03-families.json')['screen_components']:
 assert len({fold[i] for i in g if i in docs})<=1
assert all(fold[i]=='train' for i in load('r5-plan.json')['groups']['calibration'])
anchors=load(D/'anchors.json')
extra={'cut':r'\bcut\b|tăia|ta[ieĭ] .{0,16}(buc|fel)|hăcu','salt':r'\bsalt\b|săre|sare\b','soak':r'\bsoak\b|înmo|moaie|moĭ în|șadă.{0,18}apă','layer':r'\blayer|un rând','spread':r'\bspread\b|întind|întinz','melt':r'\bmelt\b|tope|topi','wash':r'\bwash\b|spel|spal','wrap':r'\bwrap\b|învel|învăl','roast':r'\broast\b|frige|fript','rub':r'\brub\b|frec','pour':r'\bpour\b|toarn|torn'}
for tag,rx in extra.items():
 v={}
 for i,a in q.items():
  for s in a['steps']:
   if re.search(rx,s['source_evidence'],re.I):v[i]=[s['order'],s['source_evidence']];break
 if len({i[:2] for i in v})==3:anchors[tag]=v
contam={i for i,a in q.items() if a['annotator_a']['equivalence_group']==a['annotator_b']['equivalence_group']=='conservative functional group or UNGROUPED' and i in {x['id'] for x in load('R7-safe/commit-092/R7-batch92/review.json')}}
assert len(contam)==406
groups={i:[k for k,v in anchors.items() if i in v] for i in sorted(contam)}
files={}
for name,obj in [('source_split',fold),('candidate_evidence',anchors),('candidate_groups',groups)]:files[name]=save(name+'.json',obj)
# Exploratory byte codec. UTF8 bytes 0..255, control tokens 256..296, no ID input.
tokens=0;counts=collections.Counter();holes=0;duplicates=collections.defaultdict(set)
for i,steps in docs.items():
 counts[fold[i]+'_'+i[:2]]+=1
 for t,ps,missing in steps:
  t=re.sub(r'(?i)\b(?:page|no\.?|fig\.?|receipt)\s*\d+|https?://\S+|\b(?:chinese|china|american|america|romanian|romania|cantonese|peking|mandarin|canton|shanghai|boston|virginia|new york|white house)\b','_',t)
  assert i.lower() not in t.lower() and src[i].lower() not in t.lower()
  duplicates[' '.join(t.lower().split())].add(fold[i])
  fact=list(t.encode());bits=[int('P'+str(j) in ps) for j in range(1,9)]
  holes+=len(missing)
  for seed in range(30):
   x=bits.copy();random.Random(f'{seed}/{i}').shuffle(x)
   arms=[[256]*8,[257+2*j+b for j,b in enumerate(bits)],[257+2*j+b for j,b in enumerate(x)],list(range(273,281))]
   for j in range(8):
    if 'P'+str(j+1) in missing:
     for arm in arms:arm[j]=281
   assert len({len(fact+arm) for arm in arms})==1
  tokens+=len(fact)+8
report=dict(files=files,source_counts=dict(counts),cross_split_identical_steps=sum(len(v)>1 for v in duplicates.values()),matched=sum(bool(v) for v in groups.values()),unmatched=[i for i,v in groups.items() if not v],tokens_per_arm=tokens,masked=holes,codec='exploratory byte preflight only',family_validation=False,training=False,wh=None)
save('stage2.json',report)
print(report,time.perf_counter()-start)
