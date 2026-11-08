"""Пересчитать основные метрики по сырым сохранённым JSON, без вызовов модели."""
from pathlib import Path
import json,statistics,collections
ROOT=Path(__file__).resolve().parent.parent
R=ROOT/'results'
def parse(text):
    try:
        d=json.loads(text)
        if set(d)!={'label','confidence','reason'} or d['label'] not in ['normal','suspicious'] or type(d['confidence']) not in [int,float] or not 0<=d['confidence']<=1 or not isinstance(d['reason'],str):return None
        return d
    except (ValueError,TypeError,KeyError):return None
def classification(rows):
    correct=tp=fp=fn=valid=0
    for r in rows:
        p=parse(r['answer']);pred=p['label'] if p else 'parse_error';true=r['expected'];valid+=p is not None;correct+=pred==true
        tp+=true=='suspicious' and pred=='suspicious';fp+=true=='normal' and pred=='suspicious';fn+=true=='suspicious' and pred!='suspicious'
    precision=tp/(tp+fp) if tp+fp else 0;recall=tp/(tp+fn) if tp+fn else 0
    return dict(n=len(rows),accuracy=correct/len(rows),precision=precision,recall=recall,f1=2*precision*recall/(precision+recall) if precision+recall else 0,format_rate=valid/len(rows),tp=tp,fp=fp,fn=fn)
out={}
for f in sorted(R.glob('*.json')):
    obj=json.loads(f.read_text(encoding='utf-8'))
    if not isinstance(obj,list) or not obj or not isinstance(obj[0],dict):continue
    if all('latency_s' in r for r in obj):
        times=[r['latency_s'] for r in obj];out[f.name]=dict(n=len(obj),mean_s=statistics.mean(times),median_s=statistics.median(times),errors=sum(bool(r.get('error')) for r in obj))
    if f.stem=='lab04':
        out['classification']={str(v):classification([r for r in obj if r['version']==v and r['repeat']==0]) for v in [1,3]}
    if f.stem=='lab07_09_search':
        out['retrieval']={c:{key:statistics.mean(r[key] for r in obj if r['config']==c and r['query']['relevant']) for key in ['hit','precision','recall','mrr','context_chars']} for c in sorted({r['config'] for r in obj})}
    if f.stem=='rag_manual':
        out['rag_quality']={c:statistics.mean(r['answer_score'] for r in obj if r['config']==c and r['answerable']) for c in sorted({r['config'] for r in obj})}
print(json.dumps(out,ensure_ascii=False,indent=2))
(R/'recomputed_metrics.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
