import json,sys,time
from pathlib import Path
ROOT=Path('/home/zhang/code/kaggle/the-pokemon-company');D=ROOT/'data/existing_model_screening_1'
sys.path.insert(0,str(ROOT/'dev/eval_infra'))
sys.path.insert(0,str(ROOT/'dev/existing_model_screening_1'))
from core import run_task
D.joinpath('run').mkdir(exist_ok=True)
tasks=json.load(open(D/'tasks.json'));t=tasks[1];lim=json.load(open(D/'limits.json'))
r=run_task(t,str(D/'run'),'canary',lim,str(D/'global_ledger.jsonl'));print(json.dumps(r,indent=1))
