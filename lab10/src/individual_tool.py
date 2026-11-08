"""Дополнительный инструмент: чтение учебных планов реагирования."""
import argparse,json
from pathlib import Path
import agent
from experiments import post,save,DATA

PLAYBOOKS=json.loads((DATA/'playbooks.json').read_text(encoding='utf-8'))
def get_playbook(playbook_id):
    return PLAYBOOKS.get(playbook_id)

SCHEMA={'type':'function','function':{'name':'get_playbook','description':'Прочитать план реагирования по ID PB-001, PB-002, PB-003 или PB-004. Только чтение.','parameters':{'type':'object','properties':{'playbook_id':{'type':'string','pattern':'^PB-[0-9]{3}$'}},'required':['playbook_id'],'additionalProperties':False}}}
TOOLS=agent.TOOLS+[SCHEMA]
def dispatch(name,raw):
    if name!='get_playbook':return agent.dispatch(name,raw)
    try:args=json.loads(raw)
    except (ValueError,TypeError):return {'code':'invalid_arguments'}
    if not isinstance(args,dict) or set(args)!={'playbook_id'} or not isinstance(args['playbook_id'],str):return {'code':'invalid_arguments'}
    if not agent.re.fullmatch(r'PB-[0-9]{3}',args['playbook_id']):return {'code':'invalid_arguments'}
    result=get_playbook(args['playbook_id'])
    return {'code':'ok','data':result} if result else {'code':'not_found'}

def self_test():
    cases=[(f'P{i}',json.dumps({'playbook_id':f'PB-{i:03}'}),'ok') for i in range(1,5)]
    cases += [('N1','{"playbook_id":"../secret"}','invalid_arguments'),('N2','{"playbook_id":"PB-001","write":true}','invalid_arguments'),('N3','{}','invalid_arguments'),('N4','{"playbook_id":"PB-999"}','not_found')]
    rows=[]
    for case,raw,expected in cases:
        result=dispatch('get_playbook',raw)
        rows.append({'id':case,'arguments':raw,'expected':expected,'actual':result['code'],'passed':result['code']==expected})
    save('lab10_individual_tests',rows)
    assert all(row['passed'] for row in rows)
    return rows

def run():
    messages=[{'role':'system','content':'Ты помощник SOC. Используй инструмент get_playbook, чтобы прочитать указанный план. Только чтение; перечисли действия из полученных данных.'},{'role':'user','content':'Покажи план PB-001.'}]
    response=post('/chat/completions',dict(model='lab-gemma',messages=messages,tools=TOOLS,tool_choice='auto',temperature=0,max_tokens=350))['choices'][0]['message']
    messages.append(response);trace=[]
    for call in (response.get('tool_calls') or [])[:3]:
        f=call['function'];result=dispatch(f['name'],f['arguments']);trace.append({'name':f['name'],'arguments':f['arguments'],'result':result})
        messages.append({'role':'tool','tool_call_id':call['id'],'content':json.dumps(result,ensure_ascii=False)})
    final=agent.llm('lab-gemma',messages,False)
    result={'trace':trace,'answer':final.get('content',''),'messages':messages}
    save('lab10_individual_run',result)
    return result

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--self-test',action='store_true');ap.add_argument('--run',action='store_true');args=ap.parse_args()
    if args.self_test:print(json.dumps(self_test(),ensure_ascii=False,indent=2))
    if args.run:print(json.dumps(run(),ensure_ascii=False,indent=2))
