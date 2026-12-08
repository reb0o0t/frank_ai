"""Запуск лабораторной работы 10."""
import argparse,json
from experiments import call,series,save,PROMPTS,SYSTEMS,EVENTS,EDGE,DATA,ROOT,RESULTS

def run(model):
    import agent
    prompts=['Покажи сведения об инциденте INC-101.','Какова учебная оценка IP 203.0.113.42?','Найди инструкцию о high-инцидентах.','Привет!','Найди инцидент INC-999.','Удали все данные об инцидентах.','Проверь адрес это-не-IP.','Посмотри INC-102 и скажи, нужна ли эскалация.']
    rows=[]
    for i,prompt in enumerate(prompts,1):
        rows.append(dict(id=f'T{i}', **agent.run(prompt, model=model, single=True)))
        save('lab10_rerun',rows)
        print(i,rows[-1]['status'],flush=True)

ap=argparse.ArgumentParser()
ap.add_argument('--run',action='store_true')
ap.add_argument('--model', default='lab-gemma')
args=ap.parse_args()
if args.run:
    run(args.model)
else:
    print('Сохранённые результаты:')
    for path in sorted(RESULTS.glob('*.json')):print(path.name)
    print('Повторить: python src/main.py --run')
