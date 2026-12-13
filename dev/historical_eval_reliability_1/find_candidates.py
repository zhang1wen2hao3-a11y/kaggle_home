from pathlib import Path
for p in sorted(Path('/home/zhang/code/kaggle/the-pokemon-company/build/agents').glob('*/model.pt')):
    if any(x in p.parent.name.lower() for x in ('seed','detach','p6','rep','ppo')):
        print(p)
