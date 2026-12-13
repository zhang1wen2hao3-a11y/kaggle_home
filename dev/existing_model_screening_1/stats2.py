import json,random,collections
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
def scores(rows):
 d=collections.defaultdict(list)
 for r in rows:d[(r['model_key'],r['opponent_id'],r['planned_seat'],r['planned_first'])].append(float(r['score']))
 return d
def model_score(d,m):
 oo=[]
 for o in OPP:
  vv=[]
  for s,f in CELLS:vv+=d.get((m,o,s,f),[])
  if vv:oo.append(sum(vv)/len(vv))
 return sum(oo)/len(oo),oo
def analyze(rows,reps=4000,seed=20261221):
 d=scores(rows);rng=random.Random(seed);est={};opps={}
 for m in MODELS:est[m],opps[m]=model_score(d,m)
 draws={m:[] for m in MODELS};deltas={m:[] for m in ('B','C','D')}
 for _ in range(reps):
  sm={}
  for m in MODELS:
   oo=[]
   for o in OPP:
    vv=[]
    for s,f in CELLS:
     a=d.get((m,o,s,f),[])
     if a:vv += [a[rng.randrange(len(a))] for _ in range(len(a))]
    if vv:oo.append(sum(vv)/len(vv))
   sm[m]=sum(oo)/len(oo)
  for m in MODELS:draws[m].append(sm[m])
  for m in ('B','C','D'):deltas[m].append(sm[m]-sm['A'])
 for m in draws:draws[m].sort()
 for m in deltas:deltas[m].sort()
 out={'n':len(rows),'counts':{m:sum(1 for r in rows if r['model_key']==m) for m in MODELS},'scores':{},'comparisons':{},'integrity':{'errors':sum(1 for r in rows if r.get('status')!='COMPLETED')}}
 for m in MODELS:
  out['scores'][m]={'score':est[m],'ci':[draws[m][100],draws[m][-100]],'opponents':dict(zip(OPP,opps[m])),'raw_win':sum(1 for r in rows if r['model_key']==m and r.get('result')==r.get('planned_seat'))/max(1,sum(1 for r in rows if r['model_key']==m)),'draws':sum(1 for r in rows if r['model_key']==m and r.get('result')==2)}
 for m in ('B','C','D'):
  dl=deltas[m];out['comparisons'][m]={'delta_pp':(est[m]-est['A'])*100,'ci_pp':[dl[100]*100,dl[-100]*100],'per_opponent_pp':[(opps[m][i]-opps['A'][i])*100 for i in range(4)]}
 # screen
 for m in ('C','D'):
  c=out['comparisons'][m];pos=sum(1 for x in c['per_opponent_pp'] if x>0);risk=min(c['per_opponent_pp'])
  if c['delta_pp']>=3 and pos>=2:verdict='SCREEN_POSITIVE'
  elif c['delta_pp']>0:verdict='SCREEN_AMBIGUOUS'
  else:verdict='SCREEN_NEGATIVE'
  c['positive_opponents']=pos;c['worst_opponent_pp']=risk;c['screen']=verdict;c['matchup_risk']=risk<-10
 return out
if __name__=='__main__':
 rows=load();out=analyze(rows);(D/'analysis.json').write_text(json.dumps(out,indent=1));print(json.dumps(out,indent=1))
