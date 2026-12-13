from pathlib import Path
p=Path('/home/zhang/code/kaggle/the-pokemon-company/dev/existing_model_screening_1/stats_fixture.py')
s=p.read_text().replace("all(v==16 for v in res['counts'].values())","all(v==32 for v in res['counts'].values())")
p.write_text(s);print('fixed counts')
