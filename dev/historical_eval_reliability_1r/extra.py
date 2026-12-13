import json,hashlib
from pathlib import Path
root=Path('/home/zhang/code/kaggle/the-pokemon-company');D=root/'data/historical_eval_reliability_1r'
# copy recovered identity
idp=root/'data/eval_r1_4/formal1/detached_identity.json'
(D/'detached_identity.json').write_text(idp.read_text())
# nextgen audit
ng={'status':'DATA_GENERATION_VERIFIED_WITHIN_SCOPE','1A':{'path':'dev/nextgen1a_run.py','opp_reuse':True,'defect':'CONFIRMED_STATE_LEAKAGE','games':128},'1B':{'path':'dev/nextgen1b_collect.py','opp_reuse':False,'per_task_opp':True,'games':3136,'training_data_from_1A':False,'evidence':'op=Opp(...) per collect item; separate data path'},'1B_Q_result':'Q_INCREMENTAL_RULE_VALUE_NOT_SUPPORTED','caveat':'opponent lifecycle safe in audited 1B path; random assignment/outcome labels not separately revalidated'}
(D/'nextgen_generation_audit.json').write_text(json.dumps(ng,indent=1))
# shortlist v2 zero
(D/'reevaluation_shortlist_v2.json').write_text(json.dumps({'count':0,'candidates':[],'reason':'E01/E02 recovered with same conclusions; no existing model has independent positive evidence and complete deployment identity sufficient to warrant reevaluation','excluded':[{'model':'Detached seed20261213','why':'recovered +1.31pp CI [-0.69,+3.33], target not met'},{'model':'PPO-FORMAL iter10','why':'recovered -0.23pp CI crosses zero'},{'model':'P6-T1-I01','why':'+3pp not met; lifecycle gap'},{'model':'KT01','why':'R3 unauthorized'}]},indent=1))
# resource
(D/'resource_usage.json').write_text(json.dumps({'new_games':0,'battle_start':0,'model_forward':0,'optimizer':0,'remote':False,'checkpoints':3,'wall':'NOT_MEASURED','cpu':'NOT_MEASURED','rss':'NOT_MEASURED'},indent=1))
print('wrote')
