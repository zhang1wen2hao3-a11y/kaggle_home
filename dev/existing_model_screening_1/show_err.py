import json
D='/home/zhang/code/kaggle/the-pokemon-company/data/existing_model_screening_1'
d=json.load(open(D+'/batch_canary.json'))
for r in d['results']:
 if r.get('status')!='COMPLETED':print(json.dumps(r,indent=1))
