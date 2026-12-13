import json,hashlib
from pathlib import Path
root=Path('/home/zhang/code/kaggle/the-pokemon-company');D=root/'data/historical_model_ranking_1';D.mkdir(exist_ok=True)
sel=[]
for name in ('cand26c6M','cand0904R1','cand9D6ER4','candf5f8E','candf5f8S'):
 p=root/'build/agents'/name/'model.pt';d=root/'build/agents'/name/'deck.csv'
 if p.exists():sel.append({'model_id':name,'model_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'deck_sha256':hashlib.sha256(d.read_bytes()).hexdigest() if d.exists() else None,'path':str(p)})
(D/'parameter_identity_index.json').write_text(json.dumps({'file_count_previous':165,'unique_file_hashes_previous':98,'all_parameter_content_rehashed':False,'selected':sel,'note':'detached 3 parameter identities confirmed in 1R; other 95 not rehashed'},indent=1))
(D/'resource_usage.json').write_text(json.dumps({'new_games':0,'battle_start':0,'model_forward':0,'optimizer':0,'remote':False,'files_read':{'model_select_results':1500,'choice_table_rows':255,'e01_rows':4400,'e02_rows':8640},'wall':'NOT_MEASURED','cpu':'NOT_MEASURED','rss':'NOT_MEASURED','concurrency':1},indent=1))
print('wrote')
