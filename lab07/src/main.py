"""Запуск лабораторной работы 7."""
import argparse,json
from experiments import call,series,save,PROMPTS,SYSTEMS,EVENTS,EDGE,DATA,ROOT,RESULTS

def run():
    from retrieval import Retriever,evaluate,QUERIES
    for size,mode in [(300,'dense'),(600,'dense'),(1200,'dense'),(600,'tfidf')]:
        ret=Retriever(size,100)
        rows=evaluate(ret,QUERIES,4,mode)
        save(f'rerun_{mode}_{size}_100_k4',rows)
        print(size,mode,len(rows))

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
