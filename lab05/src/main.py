"""Запуск лабораторной работы 5."""
import argparse,json
from experiments import call,series,save,PROMPTS,SYSTEMS,EVENTS,EDGE,DATA,ROOT,RESULTS

def run():
    series('rerun', [(dict(repeat=i + 1), dict(model='lab-qwen', prompt=PROMPTS[0], temperature=0, max_tokens=160)) for i in range(5)])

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
