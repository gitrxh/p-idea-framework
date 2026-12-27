#!/usr/bin/env python3
"""Create blind human-expert annotation tasks from public score inputs."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path

def read(paths):
    rows=[]
    for p in paths:
        for line in Path(p).open(encoding='utf-8'):
            if line.strip(): rows.append(json.loads(line))
    return rows

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--inputs',nargs='+',required=True); ap.add_argument('--output',required=True); ap.add_argument('--per-year',type=int,default=100); args=ap.parse_args()
    rows=read(args.inputs); selected=[]
    for year in (2026,2027):
        pool=[r for r in rows if int(r.get('year'))==year]; pool.sort(key=lambda r: hashlib.sha256(f"{year}:{r['id']}".encode()).hexdigest()); selected.extend(pool[:args.per_year])
    with Path(args.output).open('w',encoding='utf-8') as f:
        for r in selected:
            f.write(json.dumps({'id':r['id'],'year':r['year'],'blind_input':{'title':r.get('title',''),'abstract':r.get('abstract',''),'keywords':r.get('keywords',[])},'annotation':{'annotator_type':'human_expert','annotator_id':None,'originality':None,'contribution':None,'mechanism_specificity':None,'confidence':None,'rationale':None,'evidence_refs':[]},'held_out_targets':None},ensure_ascii=False)+'\n')
    print(json.dumps({'rows':len(selected),'per_year':args.per_year,'output':args.output},ensure_ascii=False))

if __name__=='__main__': main()
