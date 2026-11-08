"""Запуск лабораторной работы 11."""
import argparse,json
from experiments import call,series,save,PROMPTS,SYSTEMS,EVENTS,EDGE,DATA,ROOT,RESULTS

import agent
ap=argparse.ArgumentParser()
ap.add_argument('--self-test',action='store_true')
ap.add_argument('--demo',action='store_true')
args=ap.parse_args()
if args.self_test:
    print(json.dumps(agent.tests(),ensure_ascii=False,indent=2))
elif args.demo:
    print(json.dumps(agent.run('Разбери INC-101',engine=agent.demo_engine()),ensure_ascii=False,indent=2))
else:
    print('Реальные серии: python src/agent_experiments.py')
