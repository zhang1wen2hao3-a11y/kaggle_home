from pathlib import Path
p=Path('/home/zhang/code/kaggle/the-pokemon-company/dev/existing_model_screening_1/qual_audit.py')
s=p.read_text().replace("'seats':dict(collections.Counter((r.get('model_id'),r.get('planned_seat')) for r in rows))","'seats':{str(k):v for k,v in collections.Counter((r.get('model_id'),r.get('planned_seat')) for r in rows).items()}")
p.write_text(s);print('fixed')
