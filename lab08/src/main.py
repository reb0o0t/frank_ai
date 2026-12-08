"""Запуск лабораторной работы 8."""
import argparse,json
from experiments import call,series,save,PROMPTS,SYSTEMS,EVENTS,EDGE,DATA,ROOT,RESULTS

def run(model):
    from retrieval import Retriever,evaluate,rag,QUERIES
    ret=Retriever(600,100)
    for k in (2,4,8):
        rows=[]
        for result in evaluate(ret,QUERIES,k,'dense'):
            rows.append(dict(result,**rag(result['query']['question'],result['results'],model=model)))
            save(f'rerun_rag_k{k}',rows)
            print(k,len(rows),flush=True)

ap=argparse.ArgumentParser()
ap.add_argument('--run',action='store_true')
ap.add_argument('--model',default='lab-qwen')
args=ap.parse_args()
if args.run:
    run(args.model)
else:
    print('Сохранённые результаты:')
    for path in sorted(RESULTS.glob('*.json')):print(path.name)
    print('Повторить: python src/main.py --run')
