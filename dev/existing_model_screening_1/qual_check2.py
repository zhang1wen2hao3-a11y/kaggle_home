import json,collections
from pathlib import Path
D=Path('/home/zhang/code/kaggle/the-pokemon-company/data/existing_model_screening_1/run/work')
R={}
for pat in ('qual-*/result.json','qual-repl-*/result.json'):
 for p in D.glob(pat):
  r=json.loads(p.read_text());R[r['game_id']]=r
ok=[r for r in R.values() if r.get('status')=='COMPLETED']
err=[r for r in R.values() if r.get('status')!='COMPLETED']
print('unique',len(R),'completed',len(ok),'errors',[(r['game_id'],r.get('invalid_reason')) for r in err])
print('first_mismatch',sum(1 for r in ok if r.get('actual_first')!=r.get('planned_first')))
print('seats',collections.Counter(r.get('planned_seat') for r in ok))
print('cells',len({(r['model_id'],r['opponent_id'],r['planned_seat'],r['planned_first']) for r in ok}))
