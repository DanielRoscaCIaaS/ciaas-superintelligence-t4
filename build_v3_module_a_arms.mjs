import fs from 'node:fs';
import crypto from 'node:crypto';

const corpusPath=process.argv[2]||'data/slow_food_test3_v3_frozen.jsonl';
const outPath=process.argv[3]||'data/slow_food_test3_v3_module_a_arms.jsonl';
const manifestPath=process.argv[4]||'data/slow_food_test3_v3_module_a_arms.manifest.json';
if(!fs.existsSync(corpusPath)){console.error('BLOCKED: adjudicated frozen corpus is absent');process.exit(2);}
const rows=fs.readFileSync(corpusPath,'utf8').trim().split(/\r?\n/).map(JSON.parse);
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const rng=seed=>{let x=seed>>>0;return()=>((x=Math.imul(1664525,x)+1013904223>>>0)/2**32);};
const shuffle=(xs,seed)=>{const a=[...xs],r=rng(seed);for(let i=a.length-1;i;i--){const j=Math.floor(r()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a;};
const primitiveIds=['P1','P2','P3','P4','P5','P6','P7','P8'];
const specialTokens=[...primitiveIds,...primitiveIds.map(x=>'N'+x.slice(1)),...primitiveIds.map(x=>'S'+x.slice(1)),...primitiveIds.map(x=>'B'+x.slice(1))];
const output=[];
for(const r of rows){
  if(r.annotation_status!=='adjudicated')throw new Error(`${r.record_id}: not adjudicated`);
  const facts={record_id:r.record_id,material_inputs:r.material_inputs,initial_material_state:r.initial_material_state,steps:r.steps.map(s=>({order:s.order,operation:s.operation,input_state:s.input_state,intermediate_state:s.intermediate_state,observable_transformation:s.observable_transformation,output_state:s.output_state,thermal_condition:s.thermal_condition,duration:s.duration,mechanical_operations:s.mechanical_operations,source_evidence:s.source_evidence})),final_material_state:r.final_material_state,functional_family:r.functional_family,equivalence_group:r.equivalence_group};
  const factHash=hash(JSON.stringify(facts));
  for(let seed=0;seed<30;seed++){
    const map=shuffle(primitiveIds,Number.parseInt(hash(`${r.record_id}|${seed}`).slice(0,8),16));
    const codes={
      baseline_procedural_text:r.steps.map(()=>primitiveIds.map((_,i)=>`B${i+1}`)),
      ciaas_semantic:r.steps.map(s=>primitiveIds.map(p=>(s.primitives||[]).includes(p)?p:`N${p.slice(1)}`)),
      ciaas_randomized_per_record_seed:r.steps.map(s=>primitiveIds.map((p,i)=>(s.primitives||[]).includes(map[i])?p:`N${p.slice(1)}`)),
      neutral_structure_s1_s8:r.steps.map(()=>primitiveIds.map((_,i)=>`S${i+1}`))};
    for(const [arm,stepCodes] of Object.entries(codes))output.push({record_id:r.record_id,country:r.country,seed,arm,fact_hash:factHash,facts,step_codes:stepCodes});
  }
}
const body=output.map(JSON.stringify).join('\n')+'\n';fs.writeFileSync(outPath,body);
const groups=new Map();for(const x of output){const k=`${x.record_id}|${x.seed}`;if(!groups.has(k))groups.set(k,[]);groups.get(k).push(x);}
const audit=[...groups].map(([key,g])=>({key,arms:g.length,fact_hashes:new Set(g.map(x=>x.fact_hash)).size,code_slots:new Set(g.map(x=>x.step_codes.flat().length)).size}));
const failures=audit.filter(x=>x.arms!==4||x.fact_hashes!==1||x.code_slots!==1);
const manifest={status:failures.length?'FAILED':'MODULE_A_FACT_AND_SLOT_EQUIVALENCE_PASS',records:rows.length,seeds:30,arms:4,examples:output.length,special_token_contract:specialTokens,requirement:'register every special token as one tokenizer token and run tokenizer-level equality audit before training',sha256:hash(body),failures:failures.slice(0,20)};
fs.writeFileSync(manifestPath,JSON.stringify(manifest,null,2)+'\n');console.log(JSON.stringify(manifest,null,2));if(failures.length)process.exitCode=2;
