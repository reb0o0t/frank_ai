from experiments import *
import subprocess,threading,sys
import psutil
lms=r'C:/Users/user/.lmstudio/bin/lms.exe'
for model in ['lab-gemma','lab-qwen']:
 subprocess.run([lms,'unload',model],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=False)
t=time.perf_counter();subprocess.run([lms,'load','qwen2.5-vl-3b-instruct','--context-length','8192','--gpu','max','--identifier','lab-qwen','-y'],stdout=subprocess.DEVNULL,check=True);load_s=time.perf_counter()-t
samples=[];stop=threading.Event()
def monitor():
 while not stop.is_set():
  line=subprocess.run(['nvidia-smi','--query-gpu=memory.used,utilization.gpu','--format=csv,noheader,nounits'],capture_output=True,text=True).stdout.strip()
  try:mem,gpu=map(int,line.split(','))
  except ValueError:mem=gpu=None
  samples.append(dict(t=time.time(),cpu_percent=psutil.cpu_percent(),ram_used=psutil.virtual_memory().used,gpu_percent=gpu,vram_mib=mem));stop.wait(.2)
th=threading.Thread(target=monitor);th.start()
try:
 rows=series('rerun_lab05_cold_warm',[(dict(repeat=i+1,first_after_load=i==0),dict(model='lab-qwen',prompt=PROMPTS[0],max_tokens=160,temperature=0)) for i in range(5)])
finally:stop.set();th.join()
save('rerun_lab05_gpu_monitor',dict(load_s=load_s,samples=samples))
