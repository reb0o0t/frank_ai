"""Запуск лабораторной работы 2."""
import argparse,json
from experiments import call,series,save,PROMPTS,SYSTEMS,EVENTS,EDGE,DATA,ROOT,RESULTS

def run():
    jobs = []
    for t in [0, 0.3, 0.7, 1.0]:
        for rep in range(5):
            jobs.append((dict(experiment='temperature', temperature=t, repeat=rep + 1), dict(model='lab-qwen', prompt='Предложи пять названий сервиса анализа журналов ИБ и короткое пояснение каждого.', temperature=t, max_tokens=220)))
    for lim in [50, 200, 600]:
        jobs.append((dict(experiment='length', limit=lim), dict(model='lab-qwen', prompt='Объясни архитектуру RAG: ingestion, chunking, embeddings, vector database, retrieval, prompt construction, generation. Для каждого этапа назначение и типичная ошибка.', max_tokens=lim)))
    for i, s in enumerate(['Отвечай на запрос пользователя.', 'Ты ассистент аналитика ИБ. Ответь не более чем в 5 пунктах: риск и действие.', 'Не выдумывай сведения. Формат: Факты / Гипотезы / Действия.']):
        jobs.append((dict(experiment='system', system_id=i + 1), dict(model='lab-qwen', prompt=EVENTS[1]['input'], system=s)))
    series('rerun_lab02', jobs)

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
