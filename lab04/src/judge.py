from experiments import ROOT,RESULTS,save,EVENTS
from cloud_client import cloud_call
import json
rows=json.loads((RESULTS/'lab04.json').read_text(encoding='utf-8'));samples=[]
for v in [1,3]:samples += [r for r in rows if r['version']==v and r['repeat']==0][:10]
out=[]
for r in samples:
    e=next(e for e in EVENTS if e['id']==r['id'])
    prompt=json.dumps(dict(input=e['input'],instruction=r['request']['messages'][0]['content'],answer=r['answer']),ensure_ascii=False)
    result=cloud_call(prompt,system='Ты независимый оценщик. Оцени factual_correctness, completeness, instruction_following, relevance целыми 0–2. Укажи hallucination и reason. Только JSON.',max_tokens=250)
    out.append(dict(id=r['id'],version=r['version'],**result));save('rerun_judge',out)
