#!/usr/bin/env python3
"""Generate clearly-labelled Codex expert-proxy annotations on a blind sample."""
from __future__ import annotations
import argparse, concurrent.futures, hashlib, json, subprocess, time
from pathlib import Path
import requests

ENDPOINT='https://agent-team-api.lingjing-os.cn/v1/responses'

def token(path):
    ps=r'C:\WINDOWS\System32\WindowsPowerShell\v1.0\powershell.exe'; return subprocess.check_output([ps,'-NoLogo','-NoProfile','-NonInteractive','-File',str(path)],text=True).strip()

def prompt(batch):
    items=[{'id':r['id'],'year':r['year'],'title':r['blind_input']['title'][:500],'abstract':r['blind_input']['abstract'][:1400],'keywords':r['blind_input'].get('keywords',[])} for r in batch]
    text=('You are an independent expert-style annotator for Idea-Benchmark. Use only title, abstract, keywords. '
          'Do not use reviewer scores, decisions, other model scores, or external lookup. Return JSON array only. '
          'Rate originality, contribution, mechanism_specificity on 0-5 and confidence on 0-1. Originality is '
          'distinctiveness of the central idea. Contribution is expected scientific or practical importance if '
          'the claim is correct. Mechanism specificity is explanatory/intervention concreteness. Include a short '
          'rationale of at most 25 words. These are Codex expert proxies, not human labels. INPUTS='+json.dumps(items,ensure_ascii=False,separators=(',',':')))
    return text,hashlib.sha256(text.encode()).hexdigest()

def call(batch, model, tok, retries=1):
    p,h=prompt(batch); ids={r['id'] for r in batch}; err=''
    for attempt in range(retries+1):
      try:
        r=requests.post(ENDPOINT,headers={'Authorization':'Bearer '+tok,'Content-Type':'application/json'},json={'model':model,'input':[{'role':'user','content':[{'type':'input_text','text':p}]}],'reasoning':{'effort':'low'},'max_output_tokens':2500,'store':False},timeout=120); r.raise_for_status(); env=r.json(); text='\n'.join(c.get('text','') for o in env.get('output',[]) for c in o.get('content',[]) if c.get('type') in {'output_text','text'}); a,b=text.find('['),text.rfind(']'); vals=json.loads(text[a:b+1]); seen={str(v['id']) for v in vals};
        if seen!=ids: raise ValueError('missing ids')
        return vals,{'status':'ok','model':model,'prompt_sha256':h,'response_id':env.get('id')}
      except Exception as e: err=str(e); time.sleep(2**attempt)
    return [],{'status':'error','model':model,'prompt_sha256':h,'error':err}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--tasks',type=Path,required=True); ap.add_argument('--output',type=Path,required=True); ap.add_argument('--models',nargs='+',required=True); ap.add_argument('--credential-script',type=Path,default=Path(r'C:\Users\zrx\AppData\Local\CodexCLI-Lingjing\credential.ps1')); ap.add_argument('--batch-size',type=int,default=20); ap.add_argument('--workers',type=int,default=12); args=ap.parse_args()
    tasks=[json.loads(x) for x in args.tasks.read_text(encoding='utf-8').splitlines() if x.strip()]; tok=token(args.credential_script); batches=[tasks[i:i+args.batch_size] for i in range(0,len(tasks),args.batch_size)]
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open('w',encoding='utf-8') as f:
      with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        fs=[]
        for model in args.models:
          fs.extend((ex.submit(call,b,model,tok),model,b) for b in batches)
        for future,model,batch in fs:
          vals,meta=future.result(); byid={r['id']:r for r in batch}
          for v in vals:
            src=byid[str(v['id'])]; f.write(json.dumps({'id':v['id'],'year':src['year'],'blind_input':src['blind_input'],'annotation':{'annotator_type':'codex_expert_proxy','annotator_id':model,'originality':v.get('originality'),'contribution':v.get('contribution'),'mechanism_specificity':v.get('mechanism_specificity'),'confidence':v.get('confidence'),'rationale':v.get('rationale'),'evidence_refs':[]},'held_out_targets':None,'model_metadata':meta},ensure_ascii=False)+'\n')
          f.flush()
    print(json.dumps({'tasks':len(tasks),'models':args.models,'rows_expected':len(tasks)*len(args.models),'output':str(args.output)},ensure_ascii=False))

if __name__=='__main__': main()
