"""Повторный запуск выбранной лабораторной. Выполняйте из её каталога."""
from pathlib import Path
import sys,json,argparse
from experiments import call,series,save,PROMPTS,SYSTEMS,EVENTS,EDGE,DATA,ROOT,RESULTS
N=10
ap=argparse.ArgumentParser();ap.add_argument('--model',default='lab-qwen');ap.add_argument('--run',action='store_true');ap.add_argument('--self-test',action='store_true');ap.add_argument('--demo',action='store_true');args=ap.parse_args()
if args.self_test or args.demo:
    from agent import tests,run,demo_engine
    if args.self_test:print(json.dumps(tests(),ensure_ascii=False,indent=2))
    if args.demo:print(json.dumps(run('INC-101',engine=demo_engine()),ensure_ascii=False,indent=2))
elif not args.run:
    print('Сохранённые результаты:')
    for path in sorted(RESULTS.glob('*.json')):print(path.name)
    print('Для реальных повторных запросов: python src/main.py --run')
elif N==1:
    for model in [args.model]:series('rerun_'+model,[(dict(id=i+1),dict(model=model,prompt=p,max_tokens=320)) for i,p in enumerate(PROMPTS)])
elif N==2:
    jobs=[]
    for t in [0,0.3,0.7,1.0]:
        for rep in range(5):jobs.append((dict(experiment='temperature',temperature=t,repeat=rep+1),dict(model='lab-qwen',prompt='Предложи пять названий сервиса анализа журналов ИБ и короткое пояснение каждого.',temperature=t,max_tokens=220)))
    for lim in [50,200,600]:jobs.append((dict(experiment='length',limit=lim),dict(model='lab-qwen',prompt='Объясни архитектуру RAG: ingestion, chunking, embeddings, vector database, retrieval, prompt construction, generation. Для каждого этапа назначение и типичная ошибка.',max_tokens=lim)))
    for i,s in enumerate(['Отвечай на запрос пользователя.','Ты ассистент аналитика ИБ. Ответь не более чем в 5 пунктах: риск и действие.','Не выдумывай сведения. Формат: Факты / Гипотезы / Действия.']):jobs.append((dict(experiment='system',system_id=i+1),dict(model='lab-qwen',prompt=EVENTS[1]['input'],system=s)))
    series('rerun_lab02',jobs)
elif N in [3,4]:
    jobs=[(dict(id=e['id'],version=v+1,expected=e['expected'],repeat=rep),dict(model='lab-qwen',prompt=e['input'],system=SYSTEMS[v],max_tokens=160)) for v in ([0,1,2] if N==3 else [0,2]) for rep in range(4 if N==4 else 1) for e in ((EVENTS[:10]+EDGE if N==3 else EVENTS) if rep==0 else EVENTS[1:10:2])]
    series('rerun',jobs)
elif N==5:series('rerun',[(dict(repeat=i+1),dict(model='lab-qwen',prompt=PROMPTS[0],temperature=0,max_tokens=160)) for i in range(5)])
elif N==6:
    from cloud_client import cloud_call
    tests=json.loads((DATA/'lab06_tests20.json').read_text(encoding='utf-8'));rows=[]
    for i,p in enumerate(tests):
        for rep in range(3 if i<5 else 1):
            rows.append(dict(id=i+1,repeat=rep+1,mode='local',**call('lab-qwen',p,max_tokens=220)));save('rerun',rows)
            rows.append(dict(id=i+1,repeat=rep+1,mode='cloud',**cloud_call(p)));save('rerun',rows)
elif N in [7,8,9]:
    from retrieval import main
    main()
else:
    import agent
    sys.argv=['agent.py','--real'];agent.main()
