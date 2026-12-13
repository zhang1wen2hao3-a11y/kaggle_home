import json,sys
from pathlib import Path
sys.path.insert(0,'/home/zhang/code/kaggle/the-pokemon-company/dev/eval_infra')
from contracts import score_from_winner
D=Path('/home/zhang/code/kaggle/the-pokemon-company/data/existing_model_screening_1')
# deterministic fixture: 4 models x 4 opps x 4 cells x 2 games, known means
rows=[]
for m,base in [('A',.50),('B',.40),('C',.60),('D',.55)]:
 for o in range(4):
  for s in (0,1):
   for f in (0,1):
    for i in range(2):rows.append({'model_key':m,'opponent_id':o,'planned_seat':s,'planned_first':f,'score':base})
def est(rows,m):
 vals=[]
 for o in range(4):
  vv=[r['score'] for r in rows if r['model_key']==m and r['opponent_id']==o]
  vals.append(sum(vv)/len(vv))
 return sum(vals)/len(vals)
res={'score_mapping':{'win':score_from_winner(0,0),'loss':score_from_winner(1,0),'draw':score_from_winner(2,0)},'means':{m:est(rows,m) for m in 'ABCD'},'counts':{m:sum(1 for r in rows if r['model_key']==m) for m in 'ABCD'}}
res['pass']=res['score_mapping']=={'win':1.0,'loss':0.0,'draw':0.5} and all(abs(res['means'][m]-v)<1e-12 for m,v in {'A':.5,'B':.4,'C':.6,'D':.55}.items()) and all(v==32 for v in res['counts'].values())
(D/'stats_fixture.json').write_text(json.dumps(res,indent=1));print(json.dumps(res,indent=1));sys.exit(0 if res['pass'] else 1)
