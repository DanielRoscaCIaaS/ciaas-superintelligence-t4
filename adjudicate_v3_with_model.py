#!/usr/bin/env python3
"""Resumable source-grounded adjudication of two completed V3 annotation packs."""
import argparse, hashlib, json, os, re, time
from pathlib import Path

PRIMITIVES={f'P{i}' for i in range(1,9)}
SYSTEM="""You are an evidence adjudicator. Compare two blinded annotations against the supplied source span. Select or correct labels only when supported by that span. Do not decide by majority, country, preparation name, or presumed modern practice. Preserve undocumented values as null or 'undocumented'. Return exactly one JSON object with record_adjudicated, record_rationale, steps, and no prose."""
def sha(x): return hashlib.sha256(x.encode()).hexdigest()
def read(p): return [json.loads(x) for x in Path(p).read_text(encoding='utf-8').splitlines() if x.strip()]
def extract(text):
    text=re.sub(r'^```(?:json)?\s*|\s*```$','',text.strip(),flags=re.I|re.S); a=text.find('{'); b=text.rfind('}')
    if a<0 or b<a: raise ValueError('no JSON object')
    return json.loads(text[a:b+1])
def validate(o,r):
    if set(o)!= {'record_adjudicated','record_rationale','steps'} or not o['record_rationale']: raise ValueError('top-level shape')
    rr=o['record_adjudicated']; reqr={'cultural_provenance','material_inputs','initial_material_state','final_material_state','functional_family','equivalence_group'}
    if set(rr)!=reqr or not isinstance(rr['material_inputs'],list): raise ValueError('record shape')
    if len(o['steps'])!=len(r['steps']): raise ValueError('step count')
    reqs={'order','operation','input_state','intermediate_state','observable_transformation','output_state','thermal_condition','duration','mechanical_operations','primitives','rationale'}
    for got,src in zip(o['steps'],r['steps']):
        if set(got)!=reqs or got['order']!=src['order'] or not got['rationale']: raise ValueError('step shape/order/rationale')
        if not isinstance(got['primitives'],list) or not set(got['primitives'])<=PRIMITIVES: raise ValueError('primitives')
    return o
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--model',required=True); ap.add_argument('--input',default='data/v3_adjudication_queue.jsonl'); ap.add_argument('--output',required=True); ap.add_argument('--raw-dir',required=True); ap.add_argument('--max-records',type=int); ap.add_argument('--max-new-tokens',type=int,default=2200); args=ap.parse_args()
    import torch
    from transformers import AutoModelForCausalLM,AutoTokenizer
    rows=read(args.input); out=Path(args.output); raw=Path(args.raw_dir); raw.mkdir(parents=True,exist_ok=True)
    done={x['record_id']:x for x in read(out)} if out.exists() else {}
    tok=AutoTokenizer.from_pretrained(args.model,trust_remote_code=False); model=AutoModelForCausalLM.from_pretrained(args.model,torch_dtype=torch.float16,device_map='auto',trust_remote_code=False).eval(); rev=getattr(model.config,'_commit_hash',None) or 'main'
    pending=[r for r in rows if r['record_id'] not in done][:args.max_records]
    for n,r in enumerate(pending,1):
        payload={'record_id':r['record_id'],'country':r['country'],'preparation_name':r['preparation_name'],'cultural_provenance':r['cultural_provenance'],'source':r['source'],'annotator_a':r['annotator_a'],'annotator_b':r['annotator_b'],'steps':r['steps']}
        prompt='Adjudicate this record. Each output step must contain order, operation, input_state, intermediate_state, observable_transformation, output_state, thermal_condition, duration, mechanical_operations, primitives, rationale.\nINPUT='+json.dumps(payload,ensure_ascii=False)
        rendered=tok.apply_chat_template([{'role':'system','content':SYSTEM},{'role':'user','content':prompt}],tokenize=False,add_generation_prompt=True); inputs=tok(rendered,return_tensors='pt').to(model.device)
        started=time.time(); response=''; error=None
        try:
            with torch.inference_mode(): ids=model.generate(**inputs,max_new_tokens=args.max_new_tokens,do_sample=False,pad_token_id=tok.eos_token_id)
            response=tok.decode(ids[0,inputs['input_ids'].shape[1]:],skip_special_tokens=True); parsed=validate(extract(response),r)
        except Exception as e: error=f'{type(e).__name__}: {e}'
        audit={'record_id':r['record_id'],'model':args.model,'model_revision':rev,'prompt_sha256':sha(SYSTEM+'\n'+prompt),'response_sha256':sha(response),'elapsed_s':time.time()-started,'valid':error is None,'error':error,'response':response}
        (raw/f"{r['record_id']}.json").write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        if error: print(json.dumps({k:audit[k] for k in ['record_id','valid','error']}),flush=True); continue
        r['record_adjudicated']=parsed['record_adjudicated']; r['record_rationale']=parsed['record_rationale']; r['steps']=[{**src,'adjudicated':{k:v for k,v in got.items() if k not in {'order','rationale'}},'rationale':got['rationale']} for src,got in zip(r['steps'],parsed['steps'])]; r['adjudication_status']='adjudicated'; r['adjudicator']={'type':'independent_model_assisted','model':args.model,'model_revision':rev,'prompt_sha256':audit['prompt_sha256'],'response_sha256':audit['response_sha256']}
        done[r['record_id']]=r; tmp=out.with_suffix(out.suffix+'.tmp'); tmp.write_text('\n'.join(json.dumps(x,ensure_ascii=False) for x in done.values())+'\n',encoding='utf-8'); os.replace(tmp,out); print(f"ADJUDICATED {n}/{len(pending)} {r['record_id']}",flush=True)
if __name__=='__main__': main()
