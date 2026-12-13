import json,re,random,collections
from pathlib import Path
root=Path('/home/zhang/code/kaggle/the-pokemon-company');D=root/'data/historical_model_ranking_1';D.mkdir(exist_ok=True)
def score(r):
 s=r.get('seat',r.get('assigned_seat'));x=r.get('result')
 if s not in (0,1) or x not in (0,1,2):return None
 return .5 if x==2 else (1.0 if x==s else 0.0)
def boot(vals,rng,reps=10000):
 out=[];n=len(vals)
 for _ in range(reps):out.append(sum(vals[rng.randrange(n)] for _ in range(n))/n)
 out.sort();return [out[250],out[9750]]
# E01
formal=root/'data/eval_r1_4/formal1/eval';base=[];cand=[]
for p in formal.glob('*.jsonl'):
 m=re.match(r'(base|candidate)_',p.name)
 if not m:continue
 v=score(json.loads(p.read_text()))
 if v is None:continue
 (base if m.group(1)=='base' else cand).append(v)
rng=random.Random(20261219)
bd=boot(base,rng);cd=boot(cand,rng);e01={'base_n':len(base),'cand_n':len(cand),'base_mean':sum(base)/len(base),'cand_mean':sum(cand)/len(cand),'difference':sum(cand)/len(cand)-sum(base)/len(base),'ci_independent_arm':[cd[0]-bd[1],cd[1]-bd[0]],'method':'independent arm bootstrap, 10,000, seed 20261219','worker_cluster':'NOT_IDENTIFIABLE'}
# E02 parse, per seed arm independent
G=root/'data/eval_r1_4/formal1/g4/out';arm=collections.defaultdict(list)
for p in G.glob('*.jsonl'):
 m=re.match(r'(\d+)-(deployment|stochastic)-([^-]+)-(\d+)-(\d+)-(base|candidate)\.jsonl$',p.name)
 if not m:continue
 v=score(json.loads(p.read_text()))
 if v is None:continue
 arm[(m.group(1),m.group(2),m.group(6))].append(v)
e02={'by_seed':{},'rows':0}
for seed in ('20261213','20261214','20261215'):
 b=arm[(seed,'deployment','base')];c=arm[(seed,'deployment','candidate')];rng=random.Random(20261219)
 bd=boot(b,rng);cd=boot(c,rng);e02['by_seed'][seed]={'base_n':len(b),'cand_n':len(c),'difference':sum(c)/len(c)-sum(b)/len(b),'ci_independent':[cd[0]-bd[1],cd[1]-bd[0]]};e02['rows']+=len(b)+len(c)
# overall equal seed via independent per-seed means, bootstrap each arm
rng=random.Random(20261219);over=[]
for _ in range(10000):
 vals=[]
 for seed in ('20261213','20261214','20261215'):
  b=arm[(seed,'deployment','base')];c=arm[(seed,'deployment','candidate')]
  mb=sum(b[rng.randrange(len(b))] for _ in range(len(b)))/len(b);mc=sum(c[rng.randrange(len(c))] for _ in range(len(c)))/len(c);vals.append(mc-mb)
 over.append(sum(vals)/3)
over.sort();e02['overall']={'difference':sum(v['difference'] for v in e02['by_seed'].values())/3,'ci_independent':[over[250],over[9750]],'method':'seed-equal joint arm bootstrap, 10,000, seed 20261219','worker_cluster':'NOT_IDENTIFIABLE'}
out={'E01':e01,'E02':e02,'pair_cluster_previous':{'E01':[-0.026590909090909092,0.0225],'E02':[-0.006944444444444445,0.03333333333333333]}}
(D/'statistical_crosscheck.json').write_text(json.dumps(out,indent=1));print(json.dumps(out,indent=1))
