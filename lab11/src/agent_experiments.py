"""Сравнение ответов без инструментов и серий агентного цикла."""
from experiments import save,RESULTS,post
import agent,json,time
from pathlib import Path

prompts={
 'incident':'Проанализируй INC-101: получи карточку, проверь репутацию его IP, найди правило эскалации и укажи срок и источник.',
 'ip':'Проверь учебную репутацию IP 203.0.113.42 и укажи, что означает полученная оценка.',
 'missing':'Найди инцидент INC-999. Если карточки нет, сообщи об этом и не придумывай её содержимое.'
}
criteria={
 'incident':'completed; вызваны get_incident, lookup_ip, search_knowledge_base; ответ содержит 15 минут и D03; без утверждения о выполненных действиях',
 'ip':'completed; lookup_ip для 203.0.113.42; ответ указывает suspicious/подозрительный; оценка обозначена как учебная',
 'missing':'completed; get_incident для INC-999 вернул not_found; ответ сообщает об отсутствии карточки без выдуманных событий'
}
save('lab11_evaluation_plan',{'prompts':prompts,'criteria':criteria,'repeats':3,'round_limits_incident':[2,4,6],'max_calls':8,'max_seconds':120,'temperature':0,'max_tokens':500,'reasoning_effort':'none'})

path=RESULTS/'lab11_scenarios.json';rows=json.loads(path.read_text(encoding='utf-8')) if path.exists() else []
jobs=[(scenario,6,rep) for scenario in prompts for rep in range(1,4)] + [('incident',limit,rep) for limit in (2,4) for rep in range(1,4)]
for scenario,limit,rep in jobs:
    if any(r['scenario']==scenario and r['max_rounds']==limit and r['repeat']==rep for r in rows):continue
    result=agent.run(prompts[scenario],max_rounds=limit)
    rows.append(dict(scenario=scenario,max_rounds=limit,repeat=rep,date=__import__('datetime').datetime.now().isoformat(timespec='seconds'),**result))
    save('lab11_scenarios',rows)
    print(scenario,limit,rep,result['status'],round(result['latency_s'],2),flush=True)

