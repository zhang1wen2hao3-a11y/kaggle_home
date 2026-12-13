from pathlib import Path
root=Path('/home/zhang/code/kaggle/the-pokemon-company')
for base in [root/'data',root/'models',root/'external']:
    for p in base.rglob('*'):
        if p.is_file() and p.suffix in ('.pt','.bin') and any(x in p.name.lower() for x in ('seed20261213','seed20261214','seed20261215','detach')):
            print(p)
