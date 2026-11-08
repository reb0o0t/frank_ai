"""Запуск лабораторной работы 3."""
import argparse,json
from experiments import call,series,save,PROMPTS,SYSTEMS,EVENTS,EDGE,DATA,ROOT,RESULTS

def run():
    jobs = [(dict(id=e['id'], version=v + 1, expected=e['expected'], repeat=rep), dict(model='lab-qwen', prompt=e['input'], system=SYSTEMS[v], max_tokens=160)) for v in ([0, 1, 2] if 3 == 3 else [0, 2]) for rep in range(4 if 3 == 4 else 1) for e in ((EVENTS[:10] + EDGE if 3 == 3 else EVENTS) if rep == 0 else EVENTS[1:10:2])]
    series('rerun', jobs)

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
