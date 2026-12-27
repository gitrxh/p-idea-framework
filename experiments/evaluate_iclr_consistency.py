#!/usr/bin/env python3
"""Evaluate P-Idea scores against public reviewer aggregates.

Input files are JSON metric files produced by the abstract-only runner,
passed as ``--input YEAR=PATH``. Scoring must happen without review text,
reviewer ratings, or decisions in the cards. This utility joins held-out
public targets only after scoring and emits descriptive consistency metrics.
It never computes P(Accept).
"""
from __future__ import annotations
import argparse, json, math, random, statistics
from pathlib import Path
from typing import Any

def _rank(values):
    indexed=sorted(enumerate(values),key=lambda p:p[1]); ranks=[0.0]*len(values); i=0
    while i<len(indexed):
        j=i+1
        while j<len(indexed) and indexed[j][1]==indexed[i][1]: j+=1
        r=(i+1+j)/2.0
        for k in range(i,j): ranks[indexed[k][0]]=r
        i=j
    return ranks

def pearson(x,y):
    if len(x)<2:return None
    mx,my=statistics.mean(x),statistics.mean(y); dx=math.sqrt(sum((v-mx)**2 for v in x)); dy=math.sqrt(sum((v-my)**2 for v in y))
    return sum((a-mx)*(b-my) for a,b in zip(x,y))/(dx*dy) if dx and dy else None

def spearman(x,y): return pearson(_rank(x),_rank(y))

def kendall(x,y):
    c=d=tx=ty=0
    for i in range(len(x)):
        for j in range(i+1,len(x)):
            dx,dy=x[i]-x[j],y[i]-y[j]
            if dx==0 and dy==0: continue
            if dx==0: tx+=1
            elif dy==0: ty+=1
            elif dx*dy>0: c+=1
            else: d+=1
    den=math.sqrt((c+d+tx)*(c+d+ty)); return (c-d)/den if den else None

def auc(scores,labels):
    pos=[s for s,l in zip(scores,labels) if l==1]; neg=[s for s,l in zip(scores,labels) if l==0]
    if not pos or not neg:return None
    return sum(1 if p>n else .5 if p==n else 0 for p in pos for n in neg)/(len(pos)*len(neg))

def overlap(scores,target,k):
    if not scores:return None
    k=min(k,len(scores)); a={i for i,_ in sorted(enumerate(scores),key=lambda p:p[1],reverse=True)[:k]}; b={i for i,_ in sorted(enumerate(target),key=lambda p:p[1],reverse=True)[:k]}; return len(a&b)/k if k else None

def _number(row,names):
    for name in names:
        v=row.get(name)
        if isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(float(v)): return float(v)
    return None

def _decision_label(v):
    t=str(v or '').strip().lower()
    if t in {'poster','oral'}: return 1
    if t.startswith('accept') and 'conditional' not in t:return 1
    if t.startswith('reject'):return 0
    return None

def _metrics(rows, score_name, score_keys, reps, seed):
    usable=[]; miss_s=miss_t=0
    for row in rows:
        s=_number(row,score_keys); t=_number(row,('review_average','reviewer_average','review_avg'))
        if s is None:miss_s+=1
        if t is None:miss_t+=1
        if s is not None and t is not None:usable.append((row,s,t))
    scores=[x[1] for x in usable]; target=[x[2] for x in usable]
    out={'score_name':score_name,'n_usable':len(usable),'missing_score':miss_s,'missing_reviewer_average':miss_t,'coverage':len(usable)/len(rows) if rows else 0.0,'spearman_rho':spearman(scores,target),'kendall_tau':kendall(scores,target),'pearson_r':pearson(scores,target),'top_k_overlap':{f'k{k}':overlap(scores,target,k) for k in (5,10,20)}}
    if usable:
        order=sorted(range(len(usable)),key=lambda i:target[i]); q=max(1,len(order)//4); low=order[:q]; high=order[-q:]
        out['reviewer_quartiles']={'low':{'n':len(low),'review_average':statistics.mean(target[i] for i in low),'score':statistics.mean(scores[i] for i in low)},'high':{'n':len(high),'review_average':statistics.mean(target[i] for i in high),'score':statistics.mean(scores[i] for i in high)}}
        sr=_rank(scores); tr=_rank(target); gaps=[sr[i]/len(scores)-tr[i]/len(target) for i in range(len(scores))]
        out['rank_disagreement']={'mean_absolute_percentile_gap':statistics.mean(abs(v) for v in gaps),'largest_positive_gap_ids':[usable[i][0].get('id') for i in sorted(range(len(usable)),key=lambda i:gaps[i],reverse=True)[:5]],'largest_negative_gap_ids':[usable[i][0].get('id') for i in sorted(range(len(usable)),key=lambda i:gaps[i])[:5]]}
    labels=[]; label_scores=[]
    for row in rows:
        label=_decision_label(row.get('decision_label') or row.get('decision')); score=_number(row,score_keys)
        if label is not None and score is not None: labels.append(label); label_scores.append(score)
    out['decision_diagnostic']={'n_labeled':len(labels),'accept_n':sum(labels),'reject_n':len(labels)-sum(labels),'auc':auc(label_scores,labels),'warning':'descriptive held-out decision diagnostic; not P(Accept)'}
    if reps and len(usable)>=3:
        rng=random.Random(seed); rhos=[]; taus=[]
        for _ in range(reps):
            ids=[rng.randrange(len(usable)) for _ in usable]; bx=[scores[i] for i in ids]; by=[target[i] for i in ids]; r=spearman(bx,by); t=kendall(bx,by)
            if r is not None:rhos.append(r)
            if t is not None:taus.append(t)
        def ci(a):
            if not a:return None
            a.sort(); return [a[max(0,int(.025*(len(a)-1)))],a[min(len(a)-1,int(.975*(len(a)-1)))]]
        out['bootstrap']={'replicates':reps,'seed':seed,'spearman_95ci':ci(rhos),'kendall_95ci':ci(taus)}
    return out

def evaluate(label,path,reps,seed):
    payload=json.loads(path.read_text(encoding='utf-8')); rows=payload.get('rows',[]) if isinstance(payload,dict) else payload
    if not isinstance(rows,list):raise ValueError(f'{path} has no rows array')
    return {'label':label,'input':str(path),'protocol':payload.get('protocol') if isinstance(payload,dict) else None,'n_rows':len(rows),'score_axes':{'IdeaScore':_metrics(rows,'IdeaScore',('idea_score','IdeaScore'),reps,seed),'InnovationIndex':_metrics(rows,'InnovationIndex',('innovation_index','InnovationIndex'),reps,seed+1),'IdeaQuality':_metrics(rows,'IdeaQuality',('idea_quality_score','IdeaQuality'),reps,seed+2),'EvidenceCompletion':_metrics(rows,'EvidenceCompletion',('evidence_completion_score','EvidenceCompletion'),reps,seed+3)},'reviewer_scale_note':'Reviewer averages are interpreted within year/source. Different ICLR years or sources are not pooled without normalization.','score_is_not_p_accept':True}

def markdown_report(results):
    lines=['# ICLR public-review consistency diagnostics','','This report joins P-Idea machine scores to held-out public reviewer aggregates after blind scoring. It reports descriptive consistency only and never computes P(Accept).','','| Year | Axis | n usable | coverage | Spearman | Kendall | Pearson | top-5 | top-10 | decision AUC |','|---|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for result in results:
        for axis,m in result['score_axes'].items():
            f=lambda v:'missing' if v is None else f'{v:.4f}'
            lines.append(f"| {result['label']} | {axis} | {m['n_usable']} | {m['coverage']:.3f} | {f(m['spearman_rho'])} | {f(m['kendall_tau'])} | {f(m['pearson_r'])} | {f(m['top_k_overlap'].get('k5'))} | {f(m['top_k_overlap'].get('k10'))} | {f(m['decision_diagnostic'].get('auc'))} |")
    lines += ['', '## Interpretation boundaries','','- Reviewer averages are retrospective public targets, not ground-truth quality labels.','- Different ICLR years can use different rating scales and release snapshots. Metrics are interpreted within year.','- Abstract-only scoring can omit methods, experiments, rebuttals and review discussion.','- Bootstrap intervals are diagnostic and do not establish construct validity.']
    return '\n'.join(lines)+'\n'

def main():
    p=argparse.ArgumentParser(); p.add_argument('--input',action='append',required=True,help='YEAR=metrics.json, repeatable'); p.add_argument('--output-json',type=Path,required=True); p.add_argument('--output-md',type=Path,required=True); p.add_argument('--bootstrap-reps',type=int,default=2000); p.add_argument('--seed',type=int,default=20261226); a=p.parse_args(); results=[]
    for spec in a.input:
        if '=' not in spec:p.error('--input must be YEAR=PATH')
        label,path=spec.split('=',1); results.append(evaluate(label,Path(path),a.bootstrap_reps,a.seed))
    payload={'protocol':'P-Idea v0.3 public-review consistency diagnostic','results':results,'score_is_not_p_accept':True}; a.output_json.parent.mkdir(parents=True,exist_ok=True); a.output_json.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n',encoding='utf-8'); a.output_md.write_text(markdown_report(results),encoding='utf-8'); print(json.dumps({'labels':[x['label'] for x in results],'n':[x['n_rows'] for x in results]},ensure_ascii=False))

if __name__=='__main__':main()
