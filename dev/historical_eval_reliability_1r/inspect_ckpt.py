import torch,hashlib,json
from pathlib import Path
root=Path('/home/zhang/code/kaggle/the-pokemon-company')
def inspect(p):
 o=torch.load(p,map_location='cpu',weights_only=False)
 print(p.name,type(o), list(o.keys())[:10] if isinstance(o,dict) else '')
 if isinstance(o,dict):
  for k,v in o.items():
   if isinstance(v,dict):print(' ',k,len(v),list(v.keys())[:5])
for s in ('20261213','20261214','20261215'):
 for n in ('seed0_candidate.pt',f'txn1/seed{s}-0009_after.pt',f'txn1/seed{s}-0010_after.pt'):
  p=root/f'data/eval_r1_4/formal1/multiseed1_local/seed{s}/{n}'
  if p.exists():inspect(p)
