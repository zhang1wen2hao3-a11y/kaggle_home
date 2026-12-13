import hashlib,json
from pathlib import Path
root=Path('/home/zhang/code/kaggle/the-pokemon-company')
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
rows=[]
for p in sorted((root/'build/agents').glob('*/model.pt')):
 rows.append({'model_id':p.parent.name,'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size})
# selected known checkpoints outside agents
extra=[]
for p in [root/'external/ir04/unown_gradiant/ir05/ir10c2/out/ir10c2_treatment_best.pt',root/'data/eval_r1_4/formal1/multiseed1_local/seed20261213/txn1/seed20261213-0009_after.pt',root/'data/eval_r1_4/formal1/multiseed1_local/seed20261214/txn1/seed20261214-0010_after.pt',root/'data/eval_r1_4/formal1/multiseed1_local/seed20261215/txn1/seed20261215-0008_after.pt']:
 if p.exists():extra.append({'model_id':p.parent.name+'/'+p.name,'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size})
uniq={}
for r in rows+extra:uniq.setdefault(r['sha256'],[]).append(r)
out={'checkpoint_files':len(rows),'extra_files':len(extra),'unique_hashes':len(uniq),'duplicate_groups':{k:v for k,v in uniq.items() if len(v)>1},'models':rows+extra,'selected':extra}
(root/'data/historical_eval_reliability_1').mkdir(parents=True,exist_ok=True)
(root/'data/historical_eval_reliability_1/model_inventory_raw.json').write_text(json.dumps(out,indent=1));print(json.dumps({k:out[k] for k in ('checkpoint_files','extra_files','unique_hashes')},indent=1));print([(x['model_id'],x['sha256'][:12]) for x in extra])
