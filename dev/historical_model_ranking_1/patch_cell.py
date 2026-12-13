from pathlib import Path
p=Path('/home/zhang/code/kaggle/the-pokemon-company/dev/historical_model_ranking_1/audit.py')
s=p.read_text().replace("'样本量','n_games','n'","'样本场次','样本量','n_games','n'")
p.write_text(s);print('fixed n column')
