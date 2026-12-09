import fs from 'node:fs';
import crypto from 'node:crypto';

const outPath=process.argv[2]||'data/slow_food_test3_v3_module_b_smoke.json';
const h=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const makeRng=s=>{let x=s>>>0;return()=>((x=Math.imul(1664525,x)+1013904223>>>0)/2**32-.5);};
const init=seed=>{const r=makeRng(seed);return{w:Array.from({length:8},()=>r()),optimizer:{step:0,m:Array(8).fill(0)}};};
const nodes=[{id:'RO',state:init(101)},{id:'CN',state:init(202)},{id:'US',state:init(303)}];
const initial=nodes.map(n=>({id:n.id,state_hash:h(n.state)}));
if(new Set(initial.map(x=>x.state_hash)).size!==3)throw new Error('independent initialization failed');
const heldOut=new Set(['H-RO','H-CN','H-US']);
const local=[{id:'T-RO',node:'RO',x:[1,0,1,0,1,0,0,1]},{id:'T-CN',node:'CN',x:[0,1,1,0,0,1,1,0]},{id:'T-US',node:'US',x:[1,1,0,1,0,0,1,0]}];
if(local.some(x=>heldOut.has(x.id)))throw new Error('held-out leakage');
const messages=local.map(r=>({sender:r.node,source_record:r.id,codes:r.x.map((v,i)=>v?`P${i+1}`:`N${i+1}`),token_count:8,graph_hash:h(r.x)}));
if(new Set(messages.map(x=>x.token_count)).size!==1)throw new Error('message budget mismatch');
const replay=Object.fromEntries(nodes.map(n=>[n.id,messages.filter(m=>m.sender!==n.id)]));
const before=nodes.map(n=>({id:n.id,state_hash:h(n.state),step:n.state.optimizer.step}));
for(const n of nodes){
  const examples=replay[n.id];
  const grad=Array(8).fill(0);for(const m of examples)for(let i=0;i<8;i++)grad[i]+=(m.codes[i].startsWith('P')?1:-1)/examples.length;
  for(let i=0;i<8;i++){n.state.optimizer.m[i]=.9*n.state.optimizer.m[i]+.1*grad[i];n.state.w[i]-=.01*n.state.optimizer.m[i];}
  n.state.optimizer.step++;
}
const after=nodes.map(n=>({id:n.id,state_hash:h(n.state),step:n.state.optimizer.step}));
const integration=nodes.map((n,i)=>({node:n.id,replay_insertions:replay[n.id].length,parameter_hash_changed:before[i].state_hash!==after[i].state_hash,optimizer_step_incremented:after[i].step===before[i].step+1}));
const pass=integration.every(x=>x.replay_insertions===2&&x.parameter_hash_changed&&x.optimizer_step_incremented);
const report={status:pass?'MODULE_B_INTEGRATION_SMOKE_PASS':'MODULE_B_INTEGRATION_SMOKE_FAIL',scope:'technical synthetic smoke only; not an experimental result',logical_nodes:3,independent_initial_states:true,held_out_records_excluded:true,message_token_budget:8,messages,replay_buffer_sizes:Object.fromEntries(nodes.map(n=>[n.id,replay[n.id].length])),before,after,integration};
fs.writeFileSync(outPath,JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report,null,2));if(!pass)process.exitCode=2;
