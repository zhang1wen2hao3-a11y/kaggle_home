import json,random,hashlib,glob,re,statistics,collections
from pathlib import Path
root=Path('/home/zhang/code/kaggle/the-pokemon-company');D=root/'data/historical_eval_reliability_1r';D.mkdir(exist_ok=True)
def score(row):
 r=row.get('result');s=row.get('seat',row.get('assigned_seat'))
 if r not in (0,1,2) or s not in (0,1):return None
 return .5 if r==2 else (1.0 if r==s else 0.0)
def boot(vals,rng,reps=10000):
 out=[];n=len(vals)
 for _ in range(reps):out.append(sum(vals[rng.randrange(n)] for _ in range(n))/n)
 out.sort();return [out[250],out[9750]]
# E01 formal: base/candidate pair-seat
formal=root/'data/eval_r1_4/formal1/eval';rows=[];bad=0
for p in sorted(formal.glob('*.jsonl')):
 m=re.match(r'(base|candidate)_(\d+)_(\d+)\.jsonl$',p.name)
 if not m:continue
 try:r=json.loads(p.read_text())
 except Exception:bad+=1;continue
 v=score(r)
 if v is None:bad+=1;continue
 rows.append({'arm':m.group(1),'pair':int(m.group(2)),'seat':int(m.group(3)),'score':v})
by=collections.defaultdict(dict)
for x in rows:by[(x['pair'],x['seat'])][x['arm']]=x['score']
pairs=[v for v in by.values() if 'base' in v and 'candidate' in v]
base=[v['base'] for v in pairs];cand=[v['candidate'] for v in pairs]
rng=random.Random(20261218);diffs=[]
for _ in range(10000):
 s=[pairs[rng.randrange(len(pairs))] for _ in range(len(pairs))]
 diffs.append(sum(v['candidate']-v['base'] for v in s)/len(s))
diffs.sort();e01={'pairs':len(pairs),'base_n':len(base),'candidate_n':len(cand),'invalid_or_ignored':bad,'base_mean':sum(base)/len(base),'candidate_mean':sum(cand)/len(cand),'difference':sum(cand)/len(cand)-sum(base)/len(base),'ci_pair_cluster':[diffs[250],diffs[9750]],'ci_method':'pair-cluster bootstrap, 10,000, seed 20261218','pairing_validity':'PAIRING_NOT_QUALIFIED; block-cluster recovery only'}
(D/'e01_recovery.json').write_text(json.dumps(e01,indent=1));print('E01',e01)
# E02 detached
G=root/'data/eval_r1_4/formal1/g4/out';rows=[];bad=0;games=0
for p in sorted(G.glob('*.jsonl')):
 m=re.match(r'(\d+)-(deployment|stochastic)-([^-]+)-(\d+)-(\d+)-(base|candidate)\.jsonl$',p.name)
 if not m:continue
 try:r=json.loads(p.read_text())
 except Exception:bad+=1;continue
 v=score(r)
 if v is None:bad+=1;continue
 rows.append({'seed':m.group(1),'mode':m.group(2),'opp':m.group(3),'pair':int(m.group(4)),'seat':int(m.group(5)),'arm':m.group(6),'score':v});games+=1
# group by seed/mode/pair/seat
grp=collections.defaultdict(dict)
for x in rows:grp[(x['seed'],x['mode'],x['opp'],x['pair'],x['seat'])][x['arm']]=x['score']
# per seed deterministic, pair-cluster
res={}
for seed in ('20261213','20261214','20261215'):
 ps=[v for (s,m,o,p,se),v in grp.items() if s==seed and m=='deployment' and 'base' in v and 'candidate' in v]
 b=[v['base'] for v in ps];c=[v['candidate'] for v in ps];rng=random.Random(20261218);ds=[]
 for _ in range(10000):
  z=[ps[rng.randrange(len(ps))] for _ in range(len(ps))];ds.append(sum(v['candidate']-v['base'] for v in z)/len(z))
 ds.sort();res[seed]={'pairs':len(ps),'base_mean':sum(b)/len(b),'candidate_mean':sum(c)/len(c),'difference':sum(c)/len(c)-sum(b)/len(b),'ci':[ds[250],ds[9750]]}
# overall equal seed mean, joint pair resampling
seedlist=list(res);rng=random.Random(20261218);over=[]
for _ in range(10000):
 vals=[]
 for seed in seedlist:
  ps=[v for (s,m,o,p,se),v in grp.items() if s==seed and m=='deployment' and 'base' in v and 'candidate' in v]
  z=[ps[rng.randrange(len(ps))] for _ in range(len(ps))];vals.append(sum(v['candidate']-v['base'] for v in z)/len(z))
 over.append(sum(vals)/3)
over.sort();e02={'rows':games,'invalid_or_ignored':bad,'by_seed':res,'overall_equal_seed':{'difference':sum(x['difference'] for x in res.values())/3,'ci':[over[250],over[9750]],'seeds':seedlist},'ci_method':'joint pair-cluster bootstrap, 10,000, seed 20261218','pairing_validity':'PAIRING_NOT_QUALIFIED; block-cluster recovery only'}
(D/'e02_recovery.json').write_text(json.dumps(e02,indent=1));print('E02',json.dumps(e02,indent=1))
(D/'recovery_fixture.json').write_text(json.dumps({'E01':e01,'E02':e02,'source_hashes':{'formal_eval_dir':'DIRECTORY','g4_dir':'DIRECTORY'}},indent=1))
