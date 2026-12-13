import torch,hashlib,json
from pathlib import Path
root=Path('/home/zhang/code/kaggle/the-pokemon-company');base=root/'data/eval_r1_4/formal1/multiseed1_local'
cands=json.load(open(base/'g3_candidates.json'))
def chash(sd):
 h=hashlib.sha256()
 for k in sorted(sd):
  v=sd[k].detach().cpu().contiguous();h.update(k.encode());h.update(str(v.dtype).encode());h.update(str(tuple(v.shape)).encode());h.update(v.numpy().tobytes())
 return h.hexdigest()
def sd(p):
 o=torch.load(p,map_location='cpu',weights_only=False)
 return o['model'] if isinstance(o,dict) and 'model' in o else o
out={}
for seed,info in cands.items():
 cp=Path(info['candidate']);csd=sd(cp);ch=chash(csd)
 after=base/f'seed{seed}'/'txn1'/f'seed{seed}-{info["txn"].split("-")[-1]}_after.pt'
 if not after.exists():
  # find txn1 matching
  after=next((base/f'seed{seed}'/'txn1').glob(f'*{info["txn"].split("-")[-1]}_after.pt'),None)
 asd=sd(after);ok=set(asd)==set(csd) and all(torch.equal(asd[k],csd[k]) for k in csd)
 out[seed]={'candidate':str(cp),'candidate_file_sha256':info['sha256'],'candidate_param_hash':ch,'after':str(after),'after_param_hash':chash(asd),'parameter_content_identical':bool(ok),'keys_equal':set(asd)==set(csd),'candidate_key_count':len(csd),'after_key_count':len(asd)}
(base.parent/'detached_identity.json').write_text(json.dumps(out,indent=1));print(json.dumps(out,indent=1))
