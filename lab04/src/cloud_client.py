"""OpenRouter: ключ берётся только из переменной окружения."""
import os,json,time,urllib.request
def cloud_call(prompt, system='Отвечай точно и кратко на русском языке.', max_tokens=220):
    key=os.environ['OPENROUTER_API_KEY'];model=os.environ.get('OPENROUTER_MODEL','nvidia/nemotron-3.5-lightning:free')
    payload=dict(model=model,messages=[dict(role='system',content=system),dict(role='user',content=prompt)],temperature=0.2,max_tokens=max_tokens,reasoning=dict(enabled=False))
    t=time.perf_counter()
    try:
        req=urllib.request.Request('https://openrouter.ai/api/v1/chat/completions',json.dumps(payload).encode(),{'Authorization':'Bearer '+key,'Content-Type':'application/json'})
        with urllib.request.urlopen(req,timeout=60) as response:r=json.load(response)
        return dict(model=model,answer=r['choices'][0]['message'].get('content',''),usage=r.get('usage'),latency_s=time.perf_counter()-t,error=None)
    except Exception as exc:return dict(model=model,answer='',latency_s=time.perf_counter()-t,error=type(exc).__name__)
