import torch,hashlib,json
from pathlib import Path
root=Path('/home/zhang/code/kaggle/the-pokemon-company');base=root/'data/eval_r1_4/formal1/multiseed1_local'
def chash(sd):
 h=hashlib.sha256()
 for k in sorted(sd):
  v=sd[k]
  if hasattr(v,'detach'):v=v.detach().cpu().contiguous()
  h.update(k.encode());h.update(str(getattr(v,'dtype',type(v))).encode());h.update(str(tuple(v.shape) if hasattr(v,'shape') else None).encode());
  if hasattr(v,'numpy'):h.update(v.numpy().tobytes())
 return h.hexdigest()
def load(p):
 o=torch.load(p,map_location='cpu',weights_only=False)
 if isinstance(o,dict) and 'model' in o:return o['model'],o.get('meta')
 return o,None
out={}
for s in ('seed20261213','seed20261214','seed20261215'):
 cand=base/s/'seed0_candidate.pt';csd,_=load(cand);ch=chash(csd)
 rows=[]
 for p in sorted((base/s/'txn1').glob('*_after.pt')):
  sd,m=load(p);identical=(set(sd)==set(csd) and all(torch.equal(sd[k],csd[k]) for k in sd if hasattr(sd[k],'shape')==hasattr(csd[k],'shape')))
  # only tensor keys; shapes equal
  shapeok=set(sd)==set(csd) and all(tuple(sd[k].shape)==tuple(csd[k].shape) and sd[k].dtype==csd[k].dtype for k in sd)
  valok=shapeok and all(torch.equal(sd[k],csd[k]) for k in sd)
  rows.append({'file':p.name,'param_keys':len(sd),'shape_dtype_equal':shapeok,'parameter_content_equal':valok,'after_param_hash':chash(sd),'txn':m.get('txn_id') if m else None,'accepted':m.get('accepted') if m else None})
 out[s]={'candidate':str(cand),'candidate_file_sha256':hashlib.sha256(cand.read_bytes()).hexdigest(),'candidate_param_hash':ch,'matches':[r for r in rows if r['parameter_content_equal']],'rows':rows}
(base.parent/'detached_identity.json').write_text(json.dumps(out,indent=1));print(json.dumps({s:{'candidate':out[s]['candidate_file_sha256'],'matches':[r['file'] for r in out[s]['matches']]} for s in out},indent=1))
