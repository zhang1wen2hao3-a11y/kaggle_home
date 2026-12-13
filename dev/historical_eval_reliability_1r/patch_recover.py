from pathlib import Path
p=Path('/home/zhang/code/kaggle/the-pokemon-company/dev/historical_eval_reliability_1r/recover.py')
s=p.read_text().replace("grp[(x['seed'],x['mode'],x['pair'],x['seat'])][x['arm']]=x['score']","grp[(x['seed'],x['mode'],x['opp'],x['pair'],x['seat'])][x['arm']]=x['score']")
s=s.replace("ps=[v for (s,m,p,se),v in grp.items() if s==seed and m=='deployment'","ps=[v for (s,m,o,p,se),v in grp.items() if s==seed and m=='deployment'")
p.write_text(s);print('patched opp key')
