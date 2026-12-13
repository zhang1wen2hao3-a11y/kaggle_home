import json,hashlib
from pathlib import Path
D=Path('/home/zhang/code/kaggle/the-pokemon-company/data/existing_model_screening_1')
p=json.load(open(D/'protocol.json'));tasks=json.load(open(D/'tasks.json'))
out={'new_battle_start_actual':3265,'formal_completed':3200,'qualification_valid':64,'qualification_prebattle_error':1,'reserve_used':1,'global_after':8479,'global_cap':8510,'remote':False,'nproc':12,'workers':8,'formal_wall_s':1365.293,'model_forward':'REAL_DEPLOYMENT_INFERENCE_ONLY','cpu_time':'NOT_MEASURED','peak_rss':'NOT_MEASURED','protocol_sha256':hashlib.sha256((D/'protocol.json').read_bytes()).hexdigest(),'tasks_sha256':hashlib.sha256((D/'tasks.json').read_bytes()).hexdigest(),'manifest_hash':p['manifest_hash']}
(D/'resource_usage.json').write_text(json.dumps(out,indent=1));print(json.dumps(out,indent=1))
