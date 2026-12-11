from pathlib import Path as P
import os,json,re,time,hashlib,collections,msvcrt,unicodedata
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
r=load('R7-safe/commit-092/R7-batch92/review.json')
hold=set(load('private-r7/holdout.json')['ids'])
skip={'US-063-acid-salt','US-136-another-durable-ink'}
raw=P('queue.jsonl').read_bytes()
assert sha(raw)=='836a8eb11a1447e46fbf221bb8d0c401b582dca44c6c4a05459a494099bb6058'
q={x['record_id']:x for x in map(json.loads,raw.splitlines()) if x['record_id'] not in hold|skip}
assert len(q)==490
u=[x for x in r if x['status']=='uncertain']
assert len(u)==107
dec={}
def mark(nums,why,yes=False):
 for n in nums:
  assert n not in dec
  dec[n]=['supported' if yes else 'not_applicable',why]
mark([6,7,9,12,18,19,29,40,41,55,56,61,69,70,72],'Contact with cooking or soaking medium alone does not establish aggregation.')
mark([10,16,45,53,71,73,86],'Placement or garnish without a functional configuration.')
mark([11,13,44,54,58,59,60,75,78,81,82,101,106],'No explicit joining of distinct materials in the cited action.')
mark([77,79,88,102,104],'Paste or bread reference does not document combined components here.')
mark([8,43,57,91,98],'No explicit resulting material state beyond assembly, coating, seasoning or cooking.')
mark([17,51,85,87,93,96,103],'No explicit hold or recurrence. Condition, location or endpoint alone is insufficient.')
mark([49,76,89,90],'Equipment or comparison alone gives no explicit regulation.')
mark([74,95],'Serving alternatives do not specify a resource transfer.')
mark([21,27,100],'Closure, hanging or expansion alone does not document regeneration.')
mark([2],'Explicit steam exposure limit of three quarters of an hour.',True)
mark([3],'Boiling combs in water explicitly produces sweet liquor.',True)
mark([15],'Two eggs explicitly added to existing contents.',True)
mark([22],'Ten days on a specified side is an explicit process boundary.',True)
mark([30],'Hold on ice for setting.',True)
mark([31],'Second boil after adding binder.',True)
mark([36],'Prepared mould, baking and unmoulding document functional form.',True)
mark([47,64],'Transfer of named material into an existing preparation.',True)
mark([50,52],'Explicit removal of water or oil by draining changes retained material.',True)
mark([62,63],'Water added to previously fried vegetables in pan.',True)
mark([66,67,68],'Directed placement relative to heated wall. Exact figure remains unknown.',True)
mark([92],'Cooling required before application.',True)
mark([99],'Blanching followed by complete sun drying supports preservation.',True)
mark([105],'Leavening with overnight rise explicitly documented.',True)
labels=collections.defaultdict(set);mask=collections.defaultdict(set)
reviews=[]
for n,x in enumerate(u):
 i=x['id'];status,why=dec.get(n,['unknown',x['reason']])
 if i in skip:status,why='isolated','non-food'
 reviews.append(dict(index=n,id=i,step=x['step'],p=x['p'],status=status,why=why,evidence=x['evidence']))
 if status=='unknown':mask[i,x['step']].add(x['p'])
 if status=='supported':labels[i,x['step']].add(x['p'])
for x in r:
 if x['status']=='supported':labels[x['id'],x['step']].add(x['p'])
g=load('r5-plan.json')['groups']
for group in ('calibration','pilot','independent'):
 for i,steps in g[group].items():
  if i not in {x['id'] for x in r}:
   assert len(steps)==len(q[i]['steps'])
   for j,ps in enumerate(steps,1):labels[i,j].update(ps)
files={'decisions.json':save('decisions.json',reviews)}
# Only explicit operation anchors, never claims of whole-dish equivalence.
pat={'steam':r'\bsteam(?:ed|ing)?\b|abur','strain':r'\bstrain(?:ed|ing)?\b|streco|strecur','fry':r'\bfry(?:ing)?\b|prăj','boil':r'\bboil(?:ing)?\b|ferb|fiarb|fearb','bake':r'\bbake\b|coace|coptŭ','thicken':r'thicken|îngro|se leag','knead':r'knead|frăm','soak':r'\bsoak\b|înmo|moaie','beat':r'\bbeat\b|să baț|le baț','roll':r'roll out|întind','grind':r'\bpound (?:it|them|the)\b|pisez','slice':r'\bslice (?:the|them)|ta[iĭ].{0,15}feli','drain':r'\bdrain\b|scurg','cool':r'\bcool\b|răce','mix':r'\bmix\b|amest'}
docs={};anchors=collections.defaultdict(dict)
contam={x['id'] for x in r if (a:=q.get(x['id'])) and a['annotator_a']['equivalence_group']==a['annotator_b']['equivalence_group']=='conservative functional group or UNGROUPED'}
for b in range(0,len(q),25):
 batch={}
 for i in sorted(q)[b:b+25]:
  a=q[i];steps=[]
  for j,s in enumerate(a['steps'],1):
   assert s['order']==j
   t=s['source_evidence'];k=i,j
   assert not labels[k]&mask[k]
   for tag,rx in pat.items():
    if re.search(rx,t,re.I):anchors[tag].setdefault(i,[j,t])
   clean=re.sub(r'(?i)\b(chinese|china|american|america|romanian|romania|cantonese|peking|mandarin|canton|shanghai|boston|virginia|new york|white house)\b|(?:page|receipt no\.?)\s*\d+','_',t)
   clean=clean.replace(a['preparation_name'],'_')
   steps.append([clean,sorted(labels[k]),sorted(mask[k])])
  batch[i]=steps
  docs[i]=steps
 name='batch%02d.json'%(b//25)
 files[name]=save(name,batch)
 save('commit%02d.json'%(b//25),dict(files=files,count=len(docs),last=i))
assert set(docs)==set(q)
anchors={k:v for k,v in anchors.items() if len({i[:2] for i in v})==3}
files['anchors.json']=save('anchors.json',anchors)
covered=set().union(*(set(v) for v in anchors.values()))
report=dict(records=len(q),countries=dict(collections.Counter(i[:2] for i in q)),decisions=dict(collections.Counter(x['status'] for x in reviews)),contaminated_food=len(contam),anchors=len(anchors),anchored_food=len(covered&contam),unmatched=sorted(contam-covered),empty_steps=sum(not s[1] for a in docs.values() for s in a),steps=sum(map(len,docs.values())),files=files,local_wh=None,training=False)
save('stage1.json',report)
print({k:v for k,v in report.items() if k not in ['files','unmatched']},time.perf_counter()-start)
