from pathlib import Path
p=Path('/home/zhang/code/kaggle/the-pokemon-company/dev/existing_model_screening_1/run_one.py')
s=p.read_text().replace("tasks[0]","tasks[1]")
p.write_text(s);print('task1')
