import fs from 'node:fs';
import crypto from 'node:crypto';

const queuePath=process.argv[2]||'data/v3_adjudication_queue.jsonl';
const outPath=process.argv[3]||'data/slow_food_test3_v3_frozen.jsonl';
const manifestPath=process.argv[4]||'data/slow_food_test3_v3_frozen.manifest.json';
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const rows=fs.readFileSync(queuePath,'utf8').trim().split(/\r?\n/).map(JSON.parse);
const errors=[];const frozen=[];
for(const r of rows){
  if(r.adjudication_status!=='adjudicated'||!r.adjudicator||!r.record_adjudicated||!r.record_rationale){errors.push({record_id:r.record_id,error:'record_not_adjudicated'});continue;}
  const steps=[];
  for(const s of r.steps){if(!s.adjudicated||!s.rationale){errors.push({record_id:r.record_id,step:s.order,error:'step_not_adjudicated'});continue;}steps.push({order:s.order,source_evidence:s.source_evidence,...s.adjudicated});}
  if(steps.length!==r.steps.length)continue;
  frozen.push({record_id:r.record_id,preparation_name:r.preparation_name,country:r.country,cultural_provenance:r.record_adjudicated.cultural_provenance,source:r.source,
    material_inputs:r.record_adjudicated.material_inputs,initial_material_state:r.record_adjudicated.initial_material_state,steps,
    final_material_state:r.record_adjudicated.final_material_state,functional_family:r.record_adjudicated.functional_family,
    equivalence_group:r.record_adjudicated.equivalence_group,annotation_status:'adjudicated'});
}
if(errors.length||frozen.length!==501){
  console.error(JSON.stringify({status:'FREEZE_BLOCKED',records:rows.length,eligible:frozen.length,error_count:errors.length,errors:errors.slice(0,20)},null,2));process.exit(2);
}
const counts=Object.fromEntries(['RO','CN','US'].map(c=>[c,frozen.filter(x=>x.country===c).length]));
if(Object.values(counts).some(x=>x!==167)){console.error(JSON.stringify({status:'FREEZE_BLOCKED_UNBALANCED',counts},null,2));process.exit(2);}
const body=frozen.map(JSON.stringify).join('\n')+'\n';fs.writeFileSync(outPath,body);
const manifest={status:'FROZEN_ADJUDICATED_CORPUS',records:501,country_counts:counts,sha256:hash(body),source_adjudication_sha256:hash(fs.readFileSync(queuePath)),created_at:new Date().toISOString()};
fs.writeFileSync(manifestPath,JSON.stringify(manifest,null,2)+'\n');console.log(JSON.stringify(manifest,null,2));
