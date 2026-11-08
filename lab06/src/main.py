"""Запуск лабораторной работы 6."""
import argparse,json
from experiments import call,series,save,PROMPTS,SYSTEMS,EVENTS,EDGE,DATA,ROOT,RESULTS

def run():
    from cloud_client import cloud_call
    tests = json.loads((DATA / 'lab06_tests20.json').read_text(encoding='utf-8'))
    rows = []
    for i, p in enumerate(tests):
        for rep in range(3 if i < 5 else 1):
            rows.append(dict(id=i + 1, repeat=rep + 1, mode='local', **call('lab-qwen', p, max_tokens=220)))
            save('rerun', rows)
            rows.append(dict(id=i + 1, repeat=rep + 1, mode='cloud', **cloud_call(p)))
            save('rerun', rows)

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
