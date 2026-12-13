import json,random,collections,math
from pathlib import Path
D=Path('/home/zhang/code/kaggle/the-pokemon-company/data/existing_model_screening_1');W=D/'run/work'
MODELS=['A','B','C','D'];OPP=['cand7e39S','candE1D7R4','cand9D6ER4','cand3EAAR1'];CELLS=[(s,f) for s in (0,1) for f in (0,1)]
def load():
 rows=[]
 for p in W.glob('screen-*/result.json'):
  try:r=json.loads(p.read_text())
  except:continue
  if r.get('status')=='COMPLETED' and r.get('score') is not None:rows.append(r)
 return rows
def key(r):return (r['model_key'],r['opponent_id'],r['planned_seat'],r['planned_first'])
def cell_scores(rows):
 d=collections.defaultdict(list)
 for r in rows:d[key(r)].append(float(r['score']))
 return d
def est(rows,model):
 d=cell_scores(rows);opps=[]
 for o in OPP:
  vals=[]
  for s,f in CELLS:vals += d.get((model,o,s,f),[])
  if vals:opps.append(sum(vals)/len(vals))
 return sum(opps)/len(opps),opps
def boot(rows,reps=5000,seed=20261221):
 rng=random.Random(seed);d=cell_scores(rows);out={m:[] for m in MODELS}
 for _ in range(reps):
  # resample games within each cell independently (stratified independent)
  sm={m:[] for m in MODELS}
  for m in MODELS:
   oo=[]
   for o in OPP:
    vv=[]
    for s,f in CELLS:
     a=d.get((m,o,s,f),[])
     if a:vv += [a[rng.randrange(len(a))] for _ in range(len(a))]
    if vv:oo.append(sum(vv)/len(vv))
   sm[m]=sum(oo)/len(oo)
  for m in MODELS:out[m].append(sm[m])
 return {m:sorted(v) for m,v in out.items()}
def summary(rows):
 ests={};opps={}
 for m in MODELS:ests[m],opps[m]=est(rows,m)
 b=boot(rows)
 out={}
 for m in MODELS:
  v=b[m];out[m]={'score':ests[m],'ci':[v[125],v[4875]],'opponents':dict(zip(OPP,opps[m]))}
 out['comparisons']={}
 for m in ('B','C','D'):
  d=ests[m]-ests['A']; # bootstrap difference from same draws not retained; delta CI via independent normal approx
  out['comparisons'][m]={'delta_pp':d*100,'per_opponent_pp':[(opps[m][i]-opps['A'][i])*100 for i in range(len(OPP))]}
 out['n']=len(rows);out['counts']={m:sum(1 for r in rows if r['model_key']==m) for m in MODELS}
 return out
if __name__=='__main__':
 rows=load();out=summary(rows);(D/'analysis.json').write_text(json.dumps(out,indent=1));print(json.dumps(out,indent=1))
