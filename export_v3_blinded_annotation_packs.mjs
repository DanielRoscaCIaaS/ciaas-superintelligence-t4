import fs from 'node:fs';
import crypto from 'node:crypto';

const queuePath='data/slow_food_test3_v3_annotation_queue.jsonl';
const batchesPath='data/slow_food_test3_v3_annotation_batches.csv';
const outDir='data/v3_annotation_packs';
const queue=fs.readFileSync(queuePath,'utf8').trim().split(/\r?\n/).map(JSON.parse);
const csv=fs.readFileSync(batchesPath,'utf8').trim().split(/\r?\n/).slice(1);
const unquote=x=>x.replace(/^"|"$/g,'').replaceAll('""','"');
const batchById=new Map(csv.map(line=>{const c=line.match(/("(?:[^"]|"")*"|[^,]+)/g).map(unquote);return[c[2],c[0]];}));
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');
fs.mkdirSync(outDir,{recursive:true});

function pack(annotator){return queue.map(r=>({
  batch_id:batchById.get(r.candidate_id),annotator,record_id:r.candidate_id,country:r.country,
  preparation_name:r.preparation_name,cultural_provenance:r.cultural_provenance,source:r.source,
  raw_ingredients:r.raw_ingredients,
  record_annotation:{material_inputs:null,initial_material_state:null,final_material_state:null,functional_family:null,equivalence_group:null,notes:null},
  steps:r.steps.map(s=>({order:s.order,source_evidence:s.source_evidence,operation:null,input_state:null,intermediate_state:null,observable_transformation:null,output_state:null,thermal_condition:null,duration:null,mechanical_operations:null,primitives:null,notes:null})),
  submission_status:'pending'
}));}

const files=[];
for(const annotator of ['A','B']){
  const p=`${outDir}/annotator_${annotator.toLowerCase()}.jsonl`;const body=pack(annotator).map(JSON.stringify).join('\n')+'\n';fs.writeFileSync(p,body);files.push({path:p,sha256:sha(body),records:queue.length});
}
const manifest={status:'BLINDED_PACKS_READY',records:queue.length,annotators:['A','B'],contains_automated_suggestions:false,source_queue_sha256:sha(fs.readFileSync(queuePath)),files};
fs.writeFileSync(`${outDir}/manifest.json`,JSON.stringify(manifest,null,2)+'\n');console.log(JSON.stringify(manifest,null,2));

