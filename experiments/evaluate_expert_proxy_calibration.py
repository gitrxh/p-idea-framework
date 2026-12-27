#!/usr/bin/env python3
"""Evaluate Codex expert-proxy agreement and held-out reviewer alignment."""
from __future__ import annotations
import argparse, json, statistics
from pathlib import Path
from scipy.stats import spearmanr, kendalltau

def read(path):
    return [json.loads(x) for x in Path(path).read_text(encoding='utf-8').splitlines() if x.strip()]

def corr(a,b):
    if len(a)<3:return {'n':len(a),'spearman':None,'kendall':None}
    return {'n':len(a),'spearman':round(float(spearmanr(a,b).statistic),6),'kendall':round(float(kendalltau(a,b).statistic),6)}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--annotations',required=True); ap.add_argument('--targets',nargs='+',required=True); ap.add_argument('--output',required=True); ap.add_argument('--markdown',required=True); args=ap.parse_args()
    anns=read(args.annotations); targets={}
    for p in args.targets:
        for r in read(p): targets[r['id']]=r
    by_model={}; by_id={}
    for r in anns:
        m=r['annotation']['annotator_id']; by_model.setdefault(m,[]).append(r); by_id.setdefault(r['id'],{})[m]=r['annotation']
    models=sorted(by_model); pairwise={}
    for i,m1 in enumerate(models):
        for m2 in models[i+1:]:
            common=sorted(set(by_id)&{r['id'] for r in by_model[m1]}&{r['id'] for r in by_model[m2]}); pairwise[f'{m1}__{m2}']={}
            for field in ('originality','contribution','mechanism_specificity'):
                a=[by_id[x][m1][field] for x in common]; b=[by_id[x][m2][field] for x in common]; pairwise[f'{m1}__{m2}'][field]=corr(a,b)
    aggregate=[]
    for idv,ms in by_id.items():
        if len(ms)<2: continue
        row={'id':idv};
        for field in ('originality','contribution','mechanism_specificity'):
            vals=[v[field] for v in ms.values() if isinstance(v.get(field),(int,float))]; row[field]=statistics.median(vals) if vals else None
        aggregate.append(row)
    target_pairs={}
    for field in ('originality','contribution','mechanism_specificity'):
        pairs=[(r[field],targets[r['id']]['review_average']) for r in aggregate if r[field] is not None and r['id'] in targets and targets[r['id']].get('review_average') is not None]; target_pairs[field]=corr([a for a,b in pairs],[b for a,b in pairs])
    result={'annotation_type':'codex_expert_proxy','human_labels_present':False,'models':models,'rows':len(anns),'unique_ids':len(by_id),'pairwise_model_agreement':pairwise,'median_proxy_vs_reviewer_average':target_pairs,'warning':'These are Codex proxy annotations, not independent human expert ground truth.'}
    Path(args.output).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8'); lines=['# Expert proxy calibration / 专家代理校准','',f"Models: {', '.join(models)}",f"Rows: {len(anns)}; unique IDs: {len(by_id)}",'', 'These annotations are Codex expert proxies. Human expert labels remain pending.','']
    for k,v in pairwise.items(): lines += [f'## {k}', '', str(v), '']
    lines += ['## Median proxy vs reviewer average','',str(target_pairs)]
    Path(args.markdown).write_text('\n'.join(lines)+'\n',encoding='utf-8'); print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__': main()
