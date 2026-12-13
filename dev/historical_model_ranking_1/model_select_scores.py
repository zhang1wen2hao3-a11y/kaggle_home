import json,collections
from pathlib import Path
p=Path('/home/zhang/code/kaggle/the-pokemon-company/data/eval_r1_4/formal1/calibration/results.json')
R=json.load(open(p));print('n',len(R),'errors',sum(1 for x in R if x.get('error')),'first',collections.Counter(x.get('first_player') for x in R),'seats',collections.Counter(x.get('seat') for x in R))
by=collections.defaultdict(list)
for x in R:
 s=x.get('seat');res=x.get('result')
 if res in (0,1,2) and s in (0,1):sc=.5 if res==2 else (1.0 if res==s else 0.0)
 else:continue
 by[(x['learner'],x['opponent'])].append(sc)
for k,v in sorted(by.items()):print(k,len(v),round(100*sum(v)/len(v),2))
