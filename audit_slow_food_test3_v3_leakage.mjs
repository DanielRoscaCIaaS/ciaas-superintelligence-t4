import fs from 'node:fs';
import crypto from 'node:crypto';

const input = process.argv[2] || 'data/slow_food_test3_v3_candidate_ledger.jsonl';
const reportPath = process.argv[3] || 'data/slow_food_test3_v3_leakage_audit.json';
const rows = fs.readFileSync(input,'utf8').trim().split(/\r?\n/).map(JSON.parse);
const sha256 = x => crypto.createHash('sha256').update(x).digest('hex');
const normalize = x => JSON.stringify(x.raw_procedure).toLocaleLowerCase('ro').normalize('NFKD').replace(/\p{M}/gu,'').replace(/[^a-z0-9]+/g,' ').trim();
const grams = (text,n=5) => {const t=text.split(/\s+/);const s=new Set();for(let i=0;i<=t.length-n;i++)s.add(t.slice(i,i+n).join(' '));return s;};
const jac = (a,b) => {let i=0;for(const x of a)if(b.has(x))i++;return i/(a.size+b.size-i||1);};
const prepared=rows.map(r=>({...r,_norm:normalize(r),_grams:grams(normalize(r))}));
const review=[],blocking=[];
for(let i=0;i<prepared.length;i++)for(let j=i+1;j<prepared.length;j++){
  const a=prepared[i],b=prepared[j];
  if(a._grams.size<2||b._grams.size<2)continue;
  const score=jac(a._grams,b._grams);
  if(score>=0.85){const p={a:a.candidate_id,b:b.candidate_id,countries:`${a.country}-${b.country}`,jaccard_5gram:Number(score.toFixed(6))};review.push(p);if(score>=0.95)blocking.push(p);}
}
const exactHashes=new Map(),exact=[];
for(const r of prepared){const h=sha256(r._norm);if(exactHashes.has(h))exact.push({a:exactHashes.get(h),b:r.candidate_id});else exactHashes.set(h,r.candidate_id);}
const parent=new Map(rows.map(r=>[r.candidate_id,r.candidate_id]));
const find=x=>parent.get(x)===x?x:(parent.set(x,find(parent.get(x))),parent.get(x));
const join=(a,b)=>{a=find(a);b=find(b);if(a!==b)parent.set(b,a);};
for(const p of review)join(p.a,p.b);
const grouped={};for(const r of rows){const root=find(r.candidate_id);(grouped[root]??=[]).push(r.candidate_id);}
const mustShareSplitClusters=Object.values(grouped).filter(x=>x.length>1).map((members,i)=>({cluster_id:`LEAK-${String(i+1).padStart(3,'0')}`,members}));
const report={
  status:blocking.length||exact.length?'BLOCKED_FOR_DUPLICATE_REVIEW':'PASS_AT_PREREGISTERED_THRESHOLDS',
  input_sha256:sha256(fs.readFileSync(input)),records:rows.length,
  method:'Unicode-normalized word 5-gram Jaccard; review >=0.85; blocking >=0.95; exact normalized hash always blocks',
  exact_normalized_duplicates:exact,near_duplicate_review_pairs:review,blocking_pairs:blocking,must_share_split_clusters:mustShareSplitClusters,
  limitation:'This audit detects textual leakage. Semantic equivalence is handled separately and is not considered leakage by itself.'
};
fs.writeFileSync(reportPath,JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report,null,2));
if(report.status!=='PASS_AT_PREREGISTERED_THRESHOLDS')process.exitCode=2;

