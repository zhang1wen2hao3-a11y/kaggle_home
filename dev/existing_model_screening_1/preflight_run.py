import json,sys
from pathlib import Path
sys.path.insert(0,'/home/zhang/code/kaggle/the-pokemon-company/dev/eval_infra')
from preflight import check
D=Path('/home/zhang/code/kaggle/the-pokemon-company/data/existing_model_screening_1')
p=json.load(open(D/'protocol.json'));t=json.load(open(D/'tasks.json'));lim=json.load(open(D/'limits.json'))
r=check(p,t,str(D/'run'),lim);(D/'preflight.json').write_text(json.dumps(r,indent=1));print(json.dumps(r,indent=1));sys.exit(0 if r['pass'] else 1)
