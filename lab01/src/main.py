"""Запуск лабораторной работы 1."""
import argparse,json
from experiments import call,series,save,PROMPTS,SYSTEMS,EVENTS,EDGE,DATA,ROOT,RESULTS

def run():
    for model in [args.model]:
        series('rerun_' + model, [(dict(id=i + 1), dict(model=model, prompt=p, max_tokens=320)) for i, p in enumerate(PROMPTS)])

ap=argparse.ArgumentParser()
ap.add_argument('--run',action='store_true')
ap.add_argument('--model',default='lab-qwen')
args=ap.parse_args()
if args.run:
    run()
else:
    print('Сохранённые результаты:')
    for path in sorted(RESULTS.glob('*.json')):print(path.name)
    print('Повторить: python src/main.py --run')
