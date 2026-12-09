#!/usr/bin/env python3
"""Independent, resumable V3 semantic annotation with full raw-response provenance."""
import argparse, hashlib, json, os, re, time
from pathlib import Path

PRIMITIVES={f"P{i}" for i in range(1,9)}
SYSTEM="""You are an evidence-constrained food-procedure annotator. Use only the supplied historical source spans. Never modernize, infer precise temperature, duration, quantity, origin, or transformation when the source does not document it. Return exactly one JSON object and no prose. Primitive definitions: P1 meaningful repetition; P2 waiting/resting/recurrence; P3 combining materials; P4 explicit control/equilibrium/constraint; P5 deliberate shaping/form; P6 documented state/form transition; P7 transfer/allocation/resource flow; P8 preservation/fermentation/reconstitution/renewal. P6 is not automatic. Null is required for undocumented nullable facts."""

def sha(b): return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()
def read_jsonl(p): return [json.loads(x) for x in Path(p).read_text(encoding='utf-8').splitlines() if x.strip()]
def extract_json(text):
    text=re.sub(r'^```(?:json)?\s*|\s*```$','',text.strip(),flags=re.I|re.S)
    start=text.find('{'); end=text.rfind('}')
    if start<0 or end<start: raise ValueError('no JSON object')
    return json.loads(text[start:end+1])
def prompt_for(r):
    evidence=[{'order':s['order'],'source_evidence':s['source_evidence']} for s in r['steps']]
    schema={'record_annotation':{'material_inputs':[{'name':'source term','quantity':None,'unit':None,'documented_state':None,'documented':True}], 'initial_material_state':'observable state or undocumented','final_material_state':'observable state or undocumented','functional_family':'material-transformation function','equivalence_group':'conservative functional group or UNGROUPED'},'steps':[{'order':1,'operation':'documented operation','input_state':'observable or undocumented','intermediate_state':None,'observable_transformation':None,'output_state':'observable or undocumented','thermal_condition':None,'duration':None,'mechanical_operations':[],'primitives':['P3']} ]}
    return 'Annotate this record. Keep exactly the supplied step orders and one output step per source span.\nINPUT='+json.dumps({'record_id':r['record_id'],'country':r['country'],'preparation_name':r['preparation_name'],'cultural_provenance':r['cultural_provenance'],'source':r['source'],'raw_ingredients':r.get('raw_ingredients'),'steps':evidence},ensure_ascii=False)+'\nOUTPUT_SCHEMA='+json.dumps(schema,ensure_ascii=False)
def validate(obj,source):
    if set(obj)!= {'record_annotation','steps'}: raise ValueError('top-level keys')
    ra=obj['record_annotation']; required={'material_inputs','initial_material_state','final_material_state','functional_family','equivalence_group'}
    if set(ra)!=required or not isinstance(ra['material_inputs'],list): raise ValueError('record annotation shape')
    if len(obj['steps'])!=len(source['steps']): raise ValueError('step count')
    orders=[s['order'] for s in obj['steps']]
    if orders!=[s['order'] for s in source['steps']]: raise ValueError('step order')
    req={'order','operation','input_state','intermediate_state','observable_transformation','output_state','thermal_condition','duration','mechanical_operations','primitives'}
    for s in obj['steps']:
        if set(s)!=req: raise ValueError(f"step keys {s.get('order')}")
        if not isinstance(s['primitives'],list) or not set(s['primitives'])<=PRIMITIVES or len(s['primitives'])!=len(set(s['primitives'])): raise ValueError('primitives')
        if not isinstance(s['mechanical_operations'],list): raise ValueError('mechanical_operations')
    return obj
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--model',required=True); ap.add_argument('--annotator',choices=['A','B'],required=True); ap.add_argument('--input',default='data/v3_annotation_packs/annotator_a.jsonl'); ap.add_argument('--output',required=True); ap.add_argument('--raw-dir',required=True); ap.add_argument('--max-records',type=int); ap.add_argument('--max-new-tokens',type=int,default=1800); ap.add_argument('--revision',default='main'); args=ap.parse_args()
    from transformers import AutoModelForCausalLM, AutoTokenizer
    import torch
    rows=read_jsonl(args.input); out=Path(args.output); raw=Path(args.raw_dir); raw.mkdir(parents=True,exist_ok=True)
    done={x['record_id']:x for x in read_jsonl(out)} if out.exists() else {}
    tok=AutoTokenizer.from_pretrained(args.model,revision=args.revision,trust_remote_code=False)
    model=AutoModelForCausalLM.from_pretrained(args.model,revision=args.revision,torch_dtype=torch.float16,device_map='auto',trust_remote_code=False).eval()
    model_revision=getattr(model.config,'_commit_hash',None) or args.revision
    selected=[r for r in rows if r['record_id'] not in done][:args.max_records]
    for n,r in enumerate(selected,1):
        p=prompt_for(r); messages=[{'role':'system','content':SYSTEM},{'role':'user','content':p}]
        rendered=tok.apply_chat_template(messages,tokenize=False,add_generation_prompt=True)
        inputs=tok(rendered,return_tensors='pt').to(model.device)
        started=time.time(); error=None; response=''; parsed=None
        try:
            with torch.inference_mode(): ids=model.generate(**inputs,max_new_tokens=args.max_new_tokens,do_sample=False,pad_token_id=tok.eos_token_id)
            response=tok.decode(ids[0,inputs['input_ids'].shape[1]:],skip_special_tokens=True)
            parsed=validate(extract_json(response),r)
        except Exception as e: error=f'{type(e).__name__}: {e}'
        audit={'record_id':r['record_id'],'annotator':args.annotator,'model':args.model,'model_revision':model_revision,'prompt_sha256':sha(SYSTEM+'\n'+p),'response_sha256':sha(response),'elapsed_s':time.time()-started,'valid':error is None,'error':error,'response':response}
        (raw/f"{r['record_id']}.json").write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        if error: print(json.dumps({k:audit[k] for k in ['record_id','valid','error']}),flush=True); continue
        r['record_annotation']=parsed['record_annotation']; r['steps']=[{**src,**ann} for src,ann in zip(r['steps'],parsed['steps'])]; r['submission_status']='submitted'; r['annotation_provenance']={'type':'independent_model_assisted','model':args.model,'model_revision':model_revision,'prompt_sha256':audit['prompt_sha256'],'response_sha256':audit['response_sha256']}
        done[r['record_id']]=r
        tmp=out.with_suffix(out.suffix+'.tmp'); tmp.write_text('\n'.join(json.dumps(x,ensure_ascii=False) for x in done.values())+'\n',encoding='utf-8'); os.replace(tmp,out)
        print(f"ANNOTATED {n}/{len(selected)} {r['record_id']}",flush=True)
if __name__=='__main__': main()
