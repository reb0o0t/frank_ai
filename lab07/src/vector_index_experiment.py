"""Сравнение точного поиска NumPy и FAISS на одинаковых векторах."""
from retrieval import Retriever,QUERIES,embed
from experiments import save,RESULTS
import faiss,numpy as np,time,json
ret=Retriever();vectors=np.ascontiguousarray(ret.vectors,dtype='float32')
index=faiss.IndexFlatIP(vectors.shape[1]);index.add(vectors)
faiss.write_index(index,str(RESULTS/'lab07_faiss.index'))
save('lab07_faiss_metadata',ret.docs)
rows=[]
for q in QUERIES[:10]:
    vector=np.ascontiguousarray(embed([q['question']]),dtype='float32')
    # Кодирование запроса выполнено до замера, чтобы сравнивать только индекс.
    numpy_times=[];faiss_times=[]
    for _ in range(100):
        started=time.perf_counter();scores=vectors@vector[0];order=np.argsort(-scores)[:4];numpy_times.append(time.perf_counter()-started)
        started=time.perf_counter();dist,ids=index.search(vector,4);faiss_times.append(time.perf_counter()-started)
    rows.append({'query':q,'numpy_ids':[ret.docs[i]['doc_id'] for i in order],'faiss_ids':[ret.docs[i]['doc_id'] for i in ids[0]],'numpy_mean_s':float(np.mean(numpy_times)),'faiss_mean_s':float(np.mean(faiss_times)),'repeat':100,'results':[dict(ret.docs[i],score=float(score)) for i,score in zip(ids[0],dist[0])]})
save('lab07_faiss_comparison',{'faiss_version':faiss.__version__,'numpy_version':np.__version__,'index':'IndexFlatIP','n':index.ntotal,'dimension':vectors.shape[1],'rows':rows})
print('FAISS',faiss.__version__,len(rows),sum(r['numpy_ids']==r['faiss_ids'] for r in rows))
