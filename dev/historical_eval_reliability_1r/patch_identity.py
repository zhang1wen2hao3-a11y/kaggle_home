from pathlib import Path
p=Path('/home/zhang/code/kaggle/the-pokemon-company/dev/historical_eval_reliability_1r/identity.py')
s=p.read_text().replace("for s in ('20261213','20261214','20261215'):\n cand=base/s/'seed0_candidate.pt'","for s in ('seed20261213','seed20261214','seed20261215'):\n cand=base/s/'seed0_candidate.pt'")
s=s.replace("(base/s/'txn1')","(base/s/'txn1')")
p.write_text(s);print('fixed paths')
