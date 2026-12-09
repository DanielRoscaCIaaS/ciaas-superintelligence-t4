import fs from 'node:fs';
import crypto from 'node:crypto';

const aPath=process.argv[2]||'data/v3_annotation_packs/annotator_a.jsonl';
const bPath=process.argv[3]||'data/v3_annotation_packs/annotator_b.jsonl';
const outPath=process.argv[4]||'data/v3_adjudication_queue.jsonl';
const reportPath=process.argv[5]||'data/v3_adjudication_queue.report.json';
const read=p=>fs.readFileSync(p,'utf8').trim().split(/\r?\n/).map(JSON.parse);
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const canonical=x=>JSON.stringify(x===undefined?null:x);
const A=read(aPath),B=read(bPath),bm=new Map(B.map(x=>[x.record_id,x]));
const queue=[];const errors=[];let disputedSteps=0,agreedSteps=0;

for(const a of A){
  const b=bm.get(a.record_id);
  if(!b){errors.push({record_id:a.record_id,error:'missing_annotator_b'});continue;}
  if(a.submission_status!=='submitted'||b.submission_status!=='submitted'){
    errors.push({record_id:a.record_id,error:'both_submissions_required'});continue;
  }
  const bs=new Map(b.steps.map(s=>[s.order,s]));
  const stepDisputes=[];
  for(const x of a.steps){
    const y=bs.get(x.order);
    if(!y){stepDisputes.push({order:x.order,error:'missing_step_b'});disputedSteps++;continue;}
    const fields=['operation','input_state','intermediate_state','observable_transformation','output_state','thermal_condition','duration','mechanical_operations','primitives'];
    const differences=fields.filter(f=>canonical(x[f])!==canonical(y[f]));
    if(differences.length)disputedSteps++;else agreedSteps++;
    stepDisputes.push({order:x.order,source_evidence:x.source_evidence,annotator_a:Object.fromEntries(fields.map(f=>[f,x[f]])),annotator_b:Object.fromEntries(fields.map(f=>[f,y[f]])),differences,adjudicated:null,rationale:null});
  }
  const recordFields=['material_inputs','initial_material_state','final_material_state','functional_family','equivalence_group'];
  queue.push({record_id:a.record_id,country:a.country,preparation_name:a.preparation_name,cultural_provenance:a.cultural_provenance,source:a.source,
    record_differences:recordFields.filter(f=>canonical(a.record_annotation?.[f])!==canonical(b.record_annotation?.[f])),
    annotator_a:a.record_annotation,annotator_b:b.record_annotation,record_adjudicated:null,record_rationale:null,
    steps:stepDisputes,adjudication_status:'pending',adjudicator:null});
}
const body=queue.map(JSON.stringify).join('\n')+(queue.length?'\n':'');
fs.writeFileSync(outPath,body);
const report={status:errors.length?'BLOCKED_INCOMPLETE_SUBMISSIONS':'READY_FOR_ADJUDICATION',records_a:A.length,records_b:B.length,records_in_queue:queue.length,agreed_steps:agreedSteps,disputed_steps:disputedSteps,errors,output_sha256:hash(body)};
fs.writeFileSync(reportPath,JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify({...report,errors:errors.slice(0,10)},null,2));
if(errors.length)process.exitCode=2;
