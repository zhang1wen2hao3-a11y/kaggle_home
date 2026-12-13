import json,collections
from pathlib import Path
D=Path('/home/zhang/code/kaggle/the-pokemon-company/data/existing_model_screening_1');W=D/'run/work'
R={}
for pat in ('qual-*/result.json','qual-repl-*/result.json'):
 for p in W.glob(pat):
  r=json.loads(p.read_text());R[r['game_id']]=r
ok=[r for r in R.values() if r.get('status')=='COMPLETED']
err=[r for r in R.values() if r.get('status')!='COMPLETED']
out={'planned_qualification':64,'unique_records':len(R),'valid_completed':len(ok),'errors':len(err),'error_details':[(r['game_id'],r.get('invalid_reason')) for r in err],'first_mismatch':sum(1 for r in ok if r.get('actual_first')!=r.get('planned_first')),'cells':len({(r['model_id'],r['opponent_id'],r['planned_seat'],r['planned_first']) for r in ok}),'seat_counts':{str(k):v for k,v in collections.Counter(r.get('planned_seat') for r in ok).items()},'status':'PASS_64_VALID_AFTER_ONE_PREBATTLE_RETRY' if len(ok)==64 and not any(r.get('actual_first')!=r.get('planned_first') for r in ok) else 'FAIL'}
(D/'qualification.json').write_text(json.dumps(out,indent=1));print(json.dumps(out,indent=1))
