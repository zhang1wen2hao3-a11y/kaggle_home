from pathlib import Path
p=Path('/home/zhang/code/kaggle/the-pokemon-company/dev/existing_model_screening_1/stats_fixture.py')
s=p.read_text().replace("res['means']=={'A':.5,'B':.4,'C':.6,'D':.55}","all(abs(res['means'][m]-v)<1e-12 for m,v in {'A':.5,'B':.4,'C':.6,'D':.55}.items())")
p.write_text(s);print('fixed')
