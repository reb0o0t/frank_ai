from pathlib import Path
import json,statistics
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parent.parent/'results'
def read(name):return json.loads((R/(name+'.json')).read_text(encoding='utf-8'))
plt.rcParams.update({'font.family':'Times New Roman','font.size':10})
import numpy as np
data={'local':read('lab06_local')+read('lab06_extended'),'cloud':read('lab06_cloud')};manual=read('lab06_manual')
fig,ax=plt.subplots(figsize=(7,4))
ax.boxplot([[r['latency_s'] for r in data[mode]] for mode in ['local','cloud']],tick_labels=['Локальная Qwen','Облачная Nemotron'])
ax.set_ylabel('Полное время ответа, с');ax.grid(axis='y',alpha=.2);fig.tight_layout();fig.savefig(R/'lab06_latency.png',dpi=160);plt.close(fig)
groups={'Понятия':[1,13],'Классы':[2,7,8,17],'Сжатие':[3,9,18],'JSON':[4,6,16,20],'Код':[5,10,11,19],'Расчёт':[12],'Текст':[14,15]}
fig,ax=plt.subplots(figsize=(7,4));x=np.arange(len(groups))
for mode,offset,color,label in [('local',-.19,'#444444','Локальная Qwen'),('cloud',.19,'#999999','Облачная Nemotron')]:
    scores={r['id']:r['score'] for r in manual if r['mode']==mode}
    ax.bar(x+offset,[np.mean([scores[i] for i in ids]) for ids in groups.values()],.38,color=color,label=label)
ax.set_xticks(x,list(groups));ax.set_ylim(0,2.3);ax.set_ylabel('Средняя оценка по типам заданий 0-2');ax.legend(fontsize=8);fig.tight_layout();fig.savefig(R/'lab06_quality.png',dpi=160);plt.close(fig)
