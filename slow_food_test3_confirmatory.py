from __future__ import annotations
import argparse, hashlib, importlib.metadata, json, platform, random, threading, time, zipfile
from pathlib import Path
import numpy as np, pandas as pd, torch, yaml
from codecarbon import EmissionsTracker
from datasets import Dataset
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, DataCollatorForLanguageModeling, Trainer, TrainingArguments, TrainerCallback
import pynvml

ROOT=Path(__file__).resolve().parent; ARMS=['baseline','ciaas_semantic','ciaas_scrambled']; TARGET=4.5
SEEDS=[42,137,314,2025,8675309,73,101,211,509,997,1234,1777,2345,3456,4567,5678,6789,7890,8901,9012,11111,22222,33333,44444,55555,60606,70707,80808,90909,99991]
def load(a): return [json.loads(x) for x in (ROOT/'data'/f'slow_food_test3_{a}_501_v1.jsonl').read_text(encoding='utf-8').splitlines() if x]
def seedall(s): random.seed(s); np.random.seed(s); torch.manual_seed(s); torch.cuda.manual_seed_all(s)
def equalize(rows,tok,mx):
 by=[{r['record_id']:r for r in a} for a in rows];ids=sorted(by[0]);out=[[] for _ in rows];audit=[]
 if any(set(x)!=set(ids) for x in by):raise ValueError('arm record IDs differ')
 for rid in ids:
  enc=[tok(x[rid]['text'],add_special_tokens=True)['input_ids'] for x in by];n=min(mx,*map(len,enc));sp=by[0][rid]['split']
  for i,e in enumerate(enc):out[i].append({'record_id':rid,'split':sp,'input_ids':e[:n]})
  audit.append({'record_id':rid,'split':sp,'equalized_tokens_each_arm':n,**{f'{ARMS[i]}_original_tokens':len(enc[i]) for i in range(3)}})
 return out,pd.DataFrame(audit)
def ds(rows,sp):return Dataset.from_list([{'input_ids':r['input_ids'],'attention_mask':[1]*len(r['input_ids'])} for r in rows if r['split']==sp])
def model(c):
 q=BitsAndBytesConfig(load_in_4bit=True,bnb_4bit_quant_type='nf4',bnb_4bit_compute_dtype=torch.float16,bnb_4bit_use_double_quant=True)
 m=AutoModelForCausalLM.from_pretrained(c['model_name'],quantization_config=q,device_map='auto')
 return get_peft_model(m,LoraConfig(task_type='CAUSAL_LM',r=c['lora_r'],lora_alpha=c['lora_alpha'],lora_dropout=c['lora_dropout'],target_modules=['q_proj','v_proj']))
class Meter:
 def __init__(self):self.wh=0.;self.stop=False;self.lock=threading.Lock();self.samples=[]
 def start(self):
  pynvml.nvmlInit();self.h=pynvml.nvmlDeviceGetHandleByIndex(0);self.last=time.perf_counter()
  def loop():
   while not self.stop:
    now=time.perf_counter();w=pynvml.nvmlDeviceGetPowerUsage(self.h)/1000
    with self.lock:self.wh+=w*(now-self.last)/3600;self.samples.append((now,w,self.wh))
    self.last=now;time.sleep(.1)
  self.t=threading.Thread(target=loop,daemon=True);self.t.start()
 def value(self):
  with self.lock:return self.wh
 def close(self):self.stop=True;self.t.join();pynvml.nvmlShutdown()
class EvalLog(TrainerCallback):
 def __init__(self,m):self.m=m;self.rows=[]
 def on_evaluate(self,args,state,control,metrics=None,**kw):
  if metrics and 'eval_loss'in metrics:self.rows.append({'step':state.global_step,'eval_loss':float(metrics['eval_loss']),'nvml_energy_wh':self.m.value()})
def pkg(n):
 try:return importlib.metadata.version(n)
 except:return None
def hardware():
 pynvml.nvmlInit();h=pynvml.nvmlDeviceGetHandleByIndex(0);d={'gpu_name':pynvml.nvmlDeviceGetName(h),'gpu_uuid':pynvml.nvmlDeviceGetUUID(h),'driver':pynvml.nvmlSystemGetDriverVersion(),'cuda':torch.version.cuda,'python':platform.python_version(),'torch':torch.__version__,**{x:pkg(x) for x in ['transformers','peft','bitsandbytes','codecarbon','datasets']}};pynvml.nvmlShutdown();return d
def sha256(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
 return h.hexdigest()
def bundle(out,seed):
 bundle_path=out.parent/f'{out.name}_seed_{seed}_evidence.zip'
 seed_dir=out/f'seed_{seed}'
 required=[out/'token_equalization_audit.csv',out/'randomized_run_plan.csv',out/'all_results_checkpoint.csv',out/'all_results.csv']
 source=[ROOT/'config.yaml',ROOT/'slow_food_test3_confirmatory.py',ROOT/'aggregate_slow_food_test3.py',*[ROOT/'data'/f'slow_food_test3_{a}_501_v1.jsonl' for a in ARMS]]
 with zipfile.ZipFile(bundle_path,'w',zipfile.ZIP_DEFLATED) as z:
  for p in [*required,*source,*seed_dir.rglob('*')]:
   if p.is_file():z.write(p,p.relative_to(ROOT) if p.is_relative_to(ROOT) else p.relative_to(out.parent))
 manifest={'seed':seed,'arms':ARMS,'expected_runs':3,'metadata_files':len(list(seed_dir.rglob('run_metadata.json'))),'bundle':bundle_path.name,'sha256':sha256(bundle_path),'bytes':bundle_path.stat().st_size}
 manifest_path=bundle_path.with_suffix('.manifest.json');manifest_path.write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
 if manifest['metadata_files']!=3:raise RuntimeError(f'incomplete seed bundle: {manifest}')
 print('PERSISTENCE_READY',json.dumps(manifest),flush=True)
 return manifest
def run(arm,rows,tok,c,out,seed,order,max_steps,eval_steps):
 seedall(seed);m=model(c);meter=Meter();cb=EvalLog(meter);rd=out/f'seed_{seed}'/f'{order:02d}_{arm}';rd.mkdir(parents=True,exist_ok=True)
 tr=Trainer(model=m,args=TrainingArguments(output_dir=str(rd/'ckpt'),max_steps=max_steps,per_device_train_batch_size=c['batch_size'],per_device_eval_batch_size=c['batch_size'],gradient_accumulation_steps=c['gradient_accumulation_steps'],learning_rate=c['learning_rate'],logging_steps=10,eval_strategy='steps',eval_steps=eval_steps,save_strategy='no',report_to='none',fp16=True,seed=seed,data_seed=seed),train_dataset=ds(rows,'train'),eval_dataset=ds(rows,'eval'),data_collator=DataCollatorForLanguageModeling(tokenizer=tok,mlm=False),callbacks=[cb])
 cc=EmissionsTracker(project_name=f'SlowFood-Test3-{arm}',output_dir=str(rd),output_file='codecarbon.csv',measure_power_secs=1,log_level='error');meter.start();cc.start();start=time.perf_counter();res=tr.train();kwh=cc.stop() or 0.;total=meter.value();meter.close();test=tr.evaluate(ds(rows,'test'),metric_key_prefix='test')
 curve=pd.DataFrame(cb.rows);curve.to_csv(rd/'validation_energy_curve.csv',index=False);pd.DataFrame(meter.samples,columns=['perf_counter','power_w','cumulative_wh']).to_csv(rd/'nvml_10hz.csv',index=False);hit=curve[curve.eval_loss<=TARGET].head(1)
 meta={'seed':seed,'order':order,'arm':arm,'target_eval_loss':TARGET,'reached_target':not hit.empty,'steps_to_target':None if hit.empty else int(hit.step.iloc[0]),'energy_to_target_wh':None if hit.empty else float(hit.nvml_energy_wh.iloc[0]),'test_loss':float(test['test_loss']),'train_steps':res.global_step,'elapsed_seconds':time.perf_counter()-start,'nvml_energy_wh_total':total,'codecarbon_energy_wh':kwh*1000.,'codecarbon_energy_kwh_raw':kwh,'measurement_sufficient':total>=3.,**hardware()};tr.save_model(rd/'final_adapter');(rd/'run_metadata.json').write_text(json.dumps(meta,indent=2,default=str)+'\n',encoding='utf-8');del tr,m;torch.cuda.empty_cache();return meta
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--shard',type=int,choices=[0,1,2],required=True);ap.add_argument('--seed-index',type=int,choices=range(10),help='Run only one seed within the selected shard (0-9).');ap.add_argument('--max-steps',type=int,default=1000);ap.add_argument('--eval-steps',type=int,default=25);ap.add_argument('--config',type=Path,default=ROOT/'config.yaml');ap.add_argument('--output-root',type=Path,default=ROOT/'outputs',help='Use a persistent path such as Google Drive so Colab disconnects do not erase completed runs.');z=ap.parse_args();c=yaml.safe_load(z.config.read_text(encoding='utf-8'));tok=AutoTokenizer.from_pretrained(c['model_name']);tok.pad_token=tok.eos_token;raw=[load(a) for a in ARMS];eq,audit=equalize(raw,tok,c['max_length']);out=z.output_root/f'slow_food_test3_shard_{z.shard}';out.mkdir(parents=True,exist_ok=True);audit.to_csv(out/'token_equalization_audit.csv',index=False);plan=[]
 shard_seeds=SEEDS[z.shard*10:(z.shard+1)*10]
 selected_seeds=shard_seeds if z.seed_index is None else [shard_seeds[z.seed_index]]
 for seed in selected_seeds:
  order=ARMS[:];random.Random(seed).shuffle(order)
  for pos,arm in enumerate(order,1):plan.append({'seed':seed,'order':pos,'arm':arm})
 pd.DataFrame(plan).to_csv(out/'randomized_run_plan.csv',index=False);results=[]
 for x in plan:
  rd=out/f"seed_{x['seed']}"/f"{x['order']:02d}_{x['arm']}";meta_file=rd/'run_metadata.json'
  if meta_file.exists():
   saved=json.loads(meta_file.read_text(encoding='utf-8'))
   if saved.get('train_steps')==z.max_steps:
    results.append(saved);pd.DataFrame(results).to_csv(out/'all_results_checkpoint.csv',index=False);continue
  results.append(run(x['arm'],eq[ARMS.index(x['arm'])],tok,c,out,x['seed'],x['order'],z.max_steps,z.eval_steps));pd.DataFrame(results).to_csv(out/'all_results_checkpoint.csv',index=False)
 pd.DataFrame(results).to_csv(out/'all_results.csv',index=False)
 for seed in selected_seeds:bundle(out,seed)
if __name__=='__main__':main()
