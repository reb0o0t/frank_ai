from pathlib import Path
import json,statistics
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parent.parent/'results'
def read(name):return json.loads((R/(name+'.json')).read_text(encoding='utf-8'))
plt.rcParams.update({'font.family':'Times New Roman','font.size':10})
summary=read('plot_metrics')
fig,ax=plt.subplots(figsize=(7,4));xs=[300,600,1200];ax.plot(xs,[summary['search'][f'dense_{x}_100_k4']['hit'] for x in xs],marker='o',label='Hit@4');ax.plot(xs,[summary['search'][f'dense_{x}_100_k4']['mrr'] for x in xs],marker='s',label='MRR');ax.set_xlabel('Размер фрагмента, символы');ax.set_ylim(0,1.05);ax.legend();ax.grid(alpha=.2);fig.tight_layout();fig.savefig(R/'lab09_chunks.png',dpi=160);plt.close(fig)
fig,ax=plt.subplots(figsize=(7,4))
labels={'dense_600_100_k2':('k2',(-2,12)),'dense_600_100_k4':('База k4',(-30,-16)),'dense_600_100_k8':('k8',(-18,10)),'dense_300_100_k4':('300 символов',(-30,16)),'hybrid_600_100_k4':('RRF k4',(2,12))}
for config,r in summary['rag'].items():
    x=summary['search'][config]['context_chars'];ax.scatter(x,r['quality']);label,offset=labels[config];ax.annotate(label,(x,r['quality']),xytext=offset,textcoords='offset points',fontsize=8)
ax.set_ylim(1.02,1.28)
ax.set_xlabel('Средний контекст, символы');ax.set_ylabel('Оценка ответа 0-2');ax.grid(alpha=.2);fig.tight_layout();fig.savefig(R/'lab09_quality.png',dpi=160);plt.close(fig)
