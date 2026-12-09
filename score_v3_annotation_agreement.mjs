import fs from 'node:fs';

const aPath=process.argv[2]||'data/v3_annotation_packs/annotator_a.jsonl';
const bPath=process.argv[3]||'data/v3_annotation_packs/annotator_b.jsonl';
const out=process.argv[4]||'data/v3_annotation_agreement.json';
const read=p=>fs.readFileSync(p,'utf8').trim().split(/\r?\n/).map(JSON.parse);
const A=read(aPath),B=read(bPath),bm=new Map(B.map(x=>[x.record_id,x]));
const primitives=['P1','P2','P3','P4','P5','P6','P7','P8'];
const counts=Object.fromEntries(primitives.map(p=>[p,{yy:0,yn:0,ny:0,nn:0}]));
let comparedSteps=0,exactPrimitiveSets=0,operationExact=0,stateExact=0;const missing=[];
for(const a of A){const b=bm.get(a.record_id);if(!b){missing.push(a.record_id);continue;}if(a.submission_status!=='submitted'||b.submission_status!=='submitted'){missing.push(a.record_id);continue;}const bs=new Map(b.steps.map(s=>[s.order,s]));for(const x of a.steps){const y=bs.get(x.order);if(!y)continue;comparedSteps++;const ax=new Set(x.primitives||[]),by=new Set(y.primitives||[]);if([...ax].sort().join('|')===[...by].sort().join('|'))exactPrimitiveSets++;if(x.operation===y.operation)operationExact++;if(x.input_state===y.input_state&&x.output_state===y.output_state)stateExact++;for(const p of primitives){const av=ax.has(p),bv=by.has(p);counts[p][av?(bv?'yy':'yn'):(bv?'ny':'nn')]++;}}}
function kappa(c){const n=c.yy+c.yn+c.ny+c.nn;if(!n)return null;const po=(c.yy+c.nn)/n,pa=(c.yy+c.yn)/n,pb=(c.yy+c.ny)/n,pe=pa*pb+(1-pa)*(1-pb);return pe===1?1:(po-pe)/(1-pe);}
const report={status:missing.length?'INCOMPLETE_SUBMISSIONS':'READY_FOR_ADJUDICATION',records_a:A.length,records_b:B.length,missing_or_unsubmitted_records:missing,compared_steps:comparedSteps,exact_primitive_set_agreement:comparedSteps?exactPrimitiveSets/comparedSteps:null,operation_exact_agreement:comparedSteps?operationExact/comparedSteps:null,state_pair_exact_agreement:comparedSteps?stateExact/comparedSteps:null,per_primitive:Object.fromEntries(primitives.map(p=>[p,{...counts[p],cohen_kappa:kappa(counts[p])}]))};
fs.writeFileSync(out,JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report,null,2));
if(missing.length)process.exitCode=2;
