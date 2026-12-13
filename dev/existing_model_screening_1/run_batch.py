import json,sys,time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
ROOT=Path('/home/zhang/code/kaggle/the-pokemon-company');D=ROOT/'data/existing_model_screening_1'
sys.path.insert(0,str(ROOT/'dev/eval_infra'));sys.path.insert(0,str(ROOT/'dev/existing_model_screening_1'))
from core import run_task
phase=sys.argv[1];workers=int(sys.argv[2]) if len(sys.argv)>2 else 16
tasks=json.load(open(D/'tasks.json'));lim=json.load(open(D/'limits.json'))
if phase=='reserve':
    t=dict(next(x for x in tasks if x['task_id']=='qual-A-0-00'));t['task_id']='qual-repl-A-0-00';t['phase']='reserve';tasks=[t]
else:
    tasks=[x for x in tasks if x['phase']==phase]
# skip already completed / attempted
todo=[]
for t in tasks:
    p=D/'run'/'work'/t['task_id']/'result.json'
    if p.exists() and json.loads(p.read_text()).get('status')=='COMPLETED':continue
    todo.append(t)
print('phase',phase,'todo',len(todo),'workers',workers,flush=True)
out=[];t0=time.time()
with ProcessPoolExecutor(max_workers=workers) as ex:
    fs={ex.submit(run_task,t,str(D/'run'),phase,lim,str(D/'global_ledger.jsonl')):t for t in todo}
    for i,f in enumerate(as_completed(fs),1):
        t=fs[f]
        try:r=f.result();out.append(r)
        except Exception as e:out.append({'game_id':t['task_id'],'status':'ERROR','invalid_reason':repr(e)})
        if i%50==0:print('done',i,'/',len(todo),'last',out[-1].get('status'),flush=True)
elapsed=time.time()-t0
summary={'phase':phase,'requested':len(todo),'completed':sum(1 for r in out if r.get('status')=='COMPLETED'),'error':sum(1 for r in out if r.get('status')!='COMPLETED'),'elapsed':elapsed,'results':out}
(D/f'batch_{phase}.json').write_text(json.dumps(summary,indent=1));print(json.dumps({k:v for k,v in summary.items() if k!='results'},indent=1),flush=True)
