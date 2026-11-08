from pathlib import Path
import json,statistics
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parent.parent/'results'
def read(name):return json.loads((R/(name+'.json')).read_text(encoding='utf-8'))
plt.rcParams.update({'font.family':'Times New Roman','font.size':10})
agent_rows=read('lab11_scenarios');assessment=read('lab11_assessment')
fig,ax=plt.subplots(figsize=(6.5,3.6))
values=[]
for limit in (2,4,6):
    group=[r for r in assessment if r['scenario']=='incident' and r['max_rounds']==limit]
    values.append(sum(r['passed'] for r in group)/len(group)*100)
ax.bar(['2','4','6'],values,color='#777777',width=.55)
for x,y in enumerate(values):ax.text(x,y+3,f'{int(y)}%',ha='center')
ax.set_ylim(0,115);ax.set_xlabel('Максимальное число раундов');ax.set_ylabel('Правильные ответы, %');ax.grid(axis='y',alpha=.2)
fig.tight_layout();fig.savefig(R/'lab11_rounds.png',dpi=180);plt.close(fig)
fig,ax=plt.subplots(figsize=(6.5,3.6))
for scenario,label,color in [('incident','INC-101','#333333'),('ip','Проверка IP','#777777'),('missing','INC-999','#aaaaaa')]:
    group=[r for r in agent_rows if r['scenario']==scenario and r['max_rounds']==6]
    ax.scatter([r['calls'] for r in group],[r['latency_s'] for r in group],label=label,color=color,s=45)
ax.set_xlabel('Число вызовов функций');ax.set_ylabel('Полное время ответа, с');ax.set_xticks([1,2,3]);ax.legend();ax.grid(alpha=.2)
fig.tight_layout();fig.savefig(R/'lab11_latency.png',dpi=180);plt.close(fig)
