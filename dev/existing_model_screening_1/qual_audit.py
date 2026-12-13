import json,glob,collections
from pathlib import Path
D=Path('/home/zhang/code/kaggle/the-pokemon-company/data/existing_model_screening_1/run/work')
rows=[]
for p in D.glob('qual-*/result.json'):
 try:rows.append(json.loads(p.read_text()))
 except:pass
# add reserve
for p in D.glob('qual-repl-*/result.json'):
 try:rows.append(json.loads(p.read_text()))
 except:pass
errs=[r for r in rows if r.get('status')!='COMPLETED']
first_bad=[r for r in rows if r.get('actual_first')!=r.get('planned_first')]
cells=collections.Counter((r.get('model_id'),r.get('opponent_id'),r.get('planned_seat'),r.get('planned_first')) for r in rows)
out={'rows':len(rows),'errors':len(errs),'first_mismatch':len(first_bad),'cells':len(cells),'cell_counts':{str(k):v for k,v in cells.items()},'seats':{str(k):v for k,v in collections.Counter((r.get('model_id'),r.get('planned_seat')) for r in rows).items()},'error_rows':errs,'first_bad':first_bad}
(D.parent/'qualification.json').write_text(json.dumps(out,indent=1));print(json.dumps({k:v for k,v in out.items() if k not in ('cell_counts','seats','error_rows','first_bad')},indent=1))
