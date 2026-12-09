import fs from 'node:fs';
import crypto from 'node:crypto';

const input=process.argv[2]||'data/slow_food_test3_v3_annotation_queue.jsonl';
const output=process.argv[3]||'data/slow_food_test3_v3_annotation_batches.csv';
const rows=fs.readFileSync(input,'utf8').trim().split(/\r?\n/).map(JSON.parse);
const sha256=x=>crypto.createHash('sha256').update(x).digest('hex');
const pools=Object.fromEntries(['RO','CN','US'].map(c=>[c,rows.filter(r=>r.country===c).sort((a,b)=>a.candidate_id.localeCompare(b.candidate_id))]));
const ordered=[];let k=0;while(ordered.length<rows.length){for(const c of ['RO','CN','US'])if(k<pools[c].length)ordered.push(pools[c][k]);k++;}
const esc=x=>'"'+String(x??'').replaceAll('"','""')+'"';
const lines=['batch_id,batch_position,candidate_id,country,preparation_name,step_count,annotator_a_status,annotator_b_status,adjudication_status'];
for(let i=0;i<ordered.length;i++){const r=ordered[i],batch=Math.floor(i/22)+1;lines.push([`V3-${String(batch).padStart(2,'0')}`,(i%22)+1,r.candidate_id,r.country,r.preparation_name,r.steps.length,'pending','pending','blocked'].map(esc).join(','));}
fs.writeFileSync(output,lines.join('\n')+'\n');
const batches=Math.ceil(rows.length/22),manifest={records:rows.length,batches,batch_size:22,last_batch_size:rows.length-(batches-1)*22,input_sha256:sha256(fs.readFileSync(input)),output_sha256:sha256(fs.readFileSync(output)),policy:'deterministic RO/CN/US interleave; two independent annotators plus adjudication'};
fs.writeFileSync(output.replace(/\.csv$/i,'.manifest.json'),JSON.stringify(manifest,null,2)+'\n');console.log(JSON.stringify(manifest,null,2));
