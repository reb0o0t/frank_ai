"""Повторить сохранённую серию с точными payload из поля request."""
from pathlib import Path
import json,argparse,time,urllib.request
from experiments import BASE,RESULTS
ap=argparse.ArgumentParser();ap.add_argument('--file',required=True);args=ap.parse_args()
path=Path(args.file);rows=json.loads(path.read_text(encoding='utf-8'));out=[]
for row in rows:
    payload=row.get('request')
    if not payload:continue
    started=time.perf_counter()
    try:
        req=urllib.request.Request(BASE+'/chat/completions',json.dumps(payload,ensure_ascii=False).encode('utf-8'),{'Content-Type':'application/json'})
        with urllib.request.urlopen(req,timeout=120) as response:result=json.load(response)
        item=dict(request=payload,answer=result['choices'][0]['message'].get('content',''),usage=result.get('usage'),finish_reason=result['choices'][0].get('finish_reason'),error=None)
    except Exception as exc:item=dict(request=payload,answer='',error=type(exc).__name__)
    item['latency_s']=time.perf_counter()-started;out.append(item)
    (RESULTS/('replay_'+path.name)).write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print('Повторено запросов:',len(out))
