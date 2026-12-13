import json,hashlib
from pathlib import Path
root=Path('/home/zhang/code/kaggle/the-pokemon-company');D=root/'data/historical_eval_reliability_1';D.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
models=json.load(open(D/'model_inventory_raw.json'))
sel={x['model_id']:x for x in models['models']}
# evaluation inventory
evals=[
 {'eval_id':'E01','experiment_id':'PPO-FORMAL-1','date':'2026-12-12','objective':'PPO iter10 vs Base','candidate':'run3/iter10_model.pt','candidate_sha':'b469eb1717a05b36451063770bc0d0da2e3f85f3ee73906079c318112e308a40','reference':'cand0904R1','games':4400,'valid':4400,'design':'paired claims, 2200 pairs','runner':'dev/ppo3_runner.py','stat':'paired CI','effect':'-0.227pp','ci':'[-2.682,+2.205]pp','verdict':'INCONCLUSIVE / target not met','execution':'NO_CONFIRMED_STATE_LEAK','pairing':'PAIRING_INVALID_UNVERIFIED_ENGINE_INITIAL_STATE','trust':'B_RECOVERABLE_AS_INDEPENDENT','closure':'EVIDENCE_WEAKENED'},
 {'eval_id':'E02','experiment_id':'PPO-DETACHED-MULTISEED-1','date':'2026-12-13','objective':'Detached PPO vs frozen cand0904R1','candidate':'3 seeds','candidate_sha':'22f013... / 7ccbfe... / 38dd3e...','reference':'cand0904R1','games':8640,'valid':8640,'design':'3600 deterministic pairs + 720 stochastic','runner':'multiseed harness','stat':'paired seed mean','effect':'+1.31pp deterministic','ci':'[-0.70,+3.31]pp','verdict':'INCONCLUSIVE','execution':'NO_CONFIRMED_STATE_LEAK','pairing':'PAIRING_INVALID_UNVERIFIED_ENGINE_INITIAL_STATE','trust':'B_RECOVERABLE_AS_INDEPENDENT','closure':'EVIDENCE_WEAKENED'},
 {'eval_id':'E03','experiment_id':'P6-T1-I01 / EVAL-R1-4-P6','date':'2026-12-09','objective':'P6 vs Base on fixed 17-cell','candidate':'P6-T1-I01','candidate_sha':'4e731949d3183b3464f65d64788a7c09ad9955375a3b5814eb36cfb635f2c493','reference':'Base','games':13600,'valid':13589,'design':'17-cell fixed panel','runner':'remote_eval_worker/panel','stat':'equal-cell + CI','effect':'+0.241pp','ci':'[-1.120,+1.602]pp','verdict':'INCONCLUSIVE / +3pp not met','execution':'FORMAL_LIFECYCLE_MISSING','pairing':'INDEPENDENT_OR_UNVERIFIED','trust':'C_UNVERIFIED','closure':'SUPPORTED_BY_NON_EVAL'},
 {'eval_id':'E04','experiment_id':'NEXTGEN-1A','date':'2026-12-13','objective':'intervention qualification','candidate':'cand0904R1','candidate_sha':'4b5036ae8e96db4b09c8ccad0cf633b824c16bb0b2535a81d1227a49111c25f0','reference':'none','games':128,'valid':128,'design':'randomized independent','runner':'nextgen1a_run.py','stat':'descriptive','effect':'n/a','ci':'n/a','verdict':'qualification only','execution':'CONFIRMED_OPPONENT_REUSE','pairing':'NOT_APPLICABLE','trust':'D_INVALID','closure':'EVIDENCE_WEAKENED'},
 {'eval_id':'E05','experiment_id':'NEXTGEN-1B-A','date':'2026-12-13','objective':'Q head screen','candidate':'Q head only','candidate_sha':'head-only','reference':'frozen base','games':3136,'valid':3136,'design':'randomized screen','runner':'nextgen1b_collect.py','stat':'rule gain/CI','effect':'+0.00417','ci':'[-0.0264,+0.0347]','verdict':'closed negative','execution':'PER_GAME_OPP','pairing':'NOT_APPLICABLE','trust':'A_WITH_SCOPE','closure':'SUPPORTED'},
 {'eval_id':'E06','experiment_id':'SM-KT01-2','date':'2026-12-13','objective':'paired exact/masked','candidate':'KT01','candidate_sha':'7e6ac2d87c325d40da0340af849beacdba53f0fb88a918d69cb1bd66254864d5','reference':'masked','games':0,'valid':0,'design':'paired blocked','runner':'sm2u','stat':'n/a','effect':'n/a','ci':'n/a','verdict':'D_INTEGRITY_FAILURE','execution':'NO_BATTLE_SEED','pairing':'PAIRING_INVALID','trust':'D_INVALID','closure':'INSUFFICIENT'},
 {'eval_id':'E07','experiment_id':'SM-KT01-2U-R1','date':'2026-12-13','objective':'exact vs masked unpaired','candidate':'KT01','candidate_sha':'7e6ac2...','reference':'masked','games':4800,'valid':4794,'design':'independent','runner':'sm2u_run.py','stat':'cell-equal CI','effect':'+0.23pp','ci':'[-1.23,+1.73]','verdict':'INCONCLUSIVE then INVALID','execution':'CONFIRMED_OPPONENT_TRACKER_REUSE','pairing':'NOT_APPLICABLE','trust':'D_INVALID','closure':'EVIDENCE_WEAKENED'},
 {'eval_id':'E08','experiment_id':'SM-KT01-2U-R2','date':'2026-12-13','objective':'repair rerun','candidate':'KT01','candidate_sha':'7e6ac2...','reference':'masked','games':60,'valid':0,'design':'aborted','runner':'sm2u_r2_run.py','stat':'n/a','effect':'n/a','ci':'n/a','verdict':'BUDGET_ABORTED','execution':'BUDGET_VIOLATION','pairing':'NOT_APPLICABLE','trust':'D_INVALID','closure':'EVIDENCE_WEAKENED'},
 {'eval_id':'E09','experiment_id':'SLOWKING-CAPABILITY-1','date':'2026-12-13','objective':'M1-M6 diagnosis','candidate':'cand26c6M','candidate_sha':'9921a904...','reference':'none','games':136,'valid':136,'design':'descriptive','runner':'slowking_capability_1/run.py','stat':'descriptive','effect':'no defect','ci':'n/a','verdict':'B_PARTIAL','execution':'EXECUTED_ON_MODIFIED_DEPENDENCY','pairing':'NOT_APPLICABLE','trust':'B_PARTIAL','closure':'NOT_APPLICABLE'},
 {'eval_id':'E10','experiment_id':'EVAL-INFRA-QUALIFICATION-1R','date':'2026-12-13','objective':'V1 runtime qualification','candidate':'n/a','candidate_sha':'n/a','reference':'n/a','games':48,'valid':40,'design':'qualification + controlled interrupts','runner':'eval_infra','stat':'n/a','effect':'n/a','ci':'n/a','verdict':'V1 qualified','execution':'RESETOPP_PASS','pairing':'NOT_APPLICABLE','trust':'A','closure':'NOT_APPLICABLE'},
 {'eval_id':'E11','experiment_id':'BTI-1-Pilot-R1','date':'2026-12-10','objective':'boundary-targeted imitation','candidate':'D','candidate_sha':'UNKNOWN','reference':'B/C','games':1200,'valid':1200,'design':'matched pilot','runner':'BTI','stat':'matched drift','effect':'-0.1122 D-B','ci':'UNKNOWN','verdict':'pilot negative','execution':'UNVERIFIED','pairing':'PAIRING_UNVERIFIED','trust':'C','closure':'SUPPORTED_BY_NON_EVAL'},
 {'eval_id':'E12','experiment_id':'PPO-MIXED-2-PILOT','date':'2026-12-13','objective':'A/B deployment diagnostic','candidate':'P6','candidate_sha':'UNKNOWN','reference':'Base','games':0,'valid':0,'design':'closed before pilot','runner':'mixed2','stat':'n/a','effect':'n/a','ci':'n/a','verdict':'CLOSED_DIAGNOSTIC','execution':'UNVERIFIED','pairing':'UNVERIFIED','trust':'C','closure':'SUPPORTED_BY_NON_EVAL'}
]
# trust counts
trust={e['eval_id']:e['trust'] for e in evals}
(D/'eval_inventory.json').write_text(json.dumps({'evals':evals,'count':len(evals)},indent=1))
# lineage
lineage={'current_hashes':{'contracts':sha(root/'dev/eval_infra/contracts.py'),'ppo3_runner':sha(root/'dev/ppo3_runner.py'),'mixed2_collect_worker':sha(root/'dev/mixed2_collect_worker.py'),'nextgen1a_run':sha(root/'dev/nextgen1a_run.py'),'nextgen1b_collect':sha(root/'dev/nextgen1b_collect.py'),'search_agent':sha(root/'build/port_plain/ptcg/rl/search_agent.py'),'tracker':sha(root/'build/port_plain/ptcg/tracker.py')},'git_history':'NO_COMMITS_FOR_AUDITED_FILES','historical_source_versions':'UNAVAILABLE_FOR_EXACT_RUNS','status':'CURRENT_SOURCE_ONLY'}
(D/'code_lineage.json').write_text(json.dumps(lineage,indent=1))
# state leakage
leak=[
 {'eval_id':'E04','path':'dev/nextgen1a_run.py','pattern':'opps={...} outside play; reused across 128 games','opponent_reset':'mixed2_collect_worker.Opp.deck_request returns deck only','learner_reset':'InterventionRunner.deck_request resets','status':'CONFIRMED_STATE_LEAKAGE'},
 {'eval_id':'E07','path':'dev/slowking_mastery/sm2u_run.py + mixed2_collect_worker.py','pattern':'_W["opp"] reused; Opp.deck_request no tracker reset','learner_reset':'TopSearchAgent.deck_request','status':'CONFIRMED_STATE_LEAKAGE'},
 {'eval_id':'E08','path':'dev/slowking_mastery/sm2u_r2_run.py','pattern':'ResetOpp added; no formal results; debug budget 64>32','status':'CONFIRMED_BUDGET_VIOLATION'},
 {'eval_id':'E09','path':'dev/slowking_capability_1/run.py','pattern':'ResetOpp explicitly resets both','status':'NO_LEAKAGE_FOUND_IN_VERIFIED_PATH'},
 {'eval_id':'E05','path':'dev/nextgen1b_collect.py','pattern':'Opp created per task; no worker reuse','status':'NO_LEAKAGE_FOUND_IN_VERIFIED_PATH'},
 {'eval_id':'E01','path':'remote_eval_worker.py','pattern':'R.Opp per game; deck_request select=None resets','status':'NO_LEAKAGE_FOUND_IN_VERIFIED_PATH'},
 {'eval_id':'E02','path':'multiseed harness','pattern':'no shared mixed2 Opp; per-game runner','status':'NO_LEAKAGE_FOUND_IN_VERIFIED_PATH'},
 {'eval_id':'E03','path':'P6 worker','pattern':'per-task opponent; no confirmed leak','status':'UNVERIFIED_HISTORICAL_PATH'}
]
(D/'state_leakage_audit.json').write_text(json.dumps({'findings':leak,'earliest_verified':'SM-KT01-2U-R1 / NEXTGEN-1A source reuse','note':'no git history for exact versions'},indent=1))
# pairing
pair=[
 {'eval_id':'E01','design':'paired claims','evidence':'Engine battle_start random_device; no seed API','status':'PAIRING_INVALID'},
 {'eval_id':'E02','design':'paired claims','evidence':'same engine; pair ids but no initial-state match','status':'PAIRING_INVALID'},
 {'eval_id':'E03','design':'independent 17-cell','evidence':'no same-state pair claimed','status':'INDEPENDENT_OR_UNVERIFIED'},
 {'eval_id':'E06','design':'paired','evidence':'no battle seed','status':'PAIRING_INVALID'},
 {'eval_id':'E07','design':'independent','evidence':'not paired','status':'INDEPENDENT_DESIGN'},
 {'eval_id':'E04','design':'randomized independent','evidence':'not paired','status':'INDEPENDENT_DESIGN'},
 {'eval_id':'E05','design':'randomized independent','evidence':'not paired','status':'INDEPENDENT_DESIGN'},
 {'eval_id':'E11','design':'matched pilot','evidence':'not enough source','status':'PAIRING_UNVERIFIED'}
]
(D/'pairing_audit.json').write_text(json.dumps({'findings':pair},indent=1))
# trust matrix
(D/'trust_matrix.json').write_text(json.dumps({'evals':[{'eval_id':e['eval_id'],'trust':e['trust'],'execution':e['execution'],'pairing':e['pairing'],'closure':e['closure']} for e in evals]},indent=1))
# closure
(D/'research_closure_review.json').write_text(json.dumps({'routes':[
 {'route':'BC / human-supervised','status':'CLOSURE_SUPPORTED_BY_NON_EVAL_EVIDENCE','evidence':'BTI/guardrail/offline negatives; eval defects do not erase'},
 {'route':'PPO-FORMAL-1','status':'CLOSURE_EVIDENCE_WEAKENED','reason':'paired design invalid; independent effect not recovered'},
 {'route':'PPO-DETACHED-MULTISEED-1','status':'CLOSURE_EVIDENCE_WEAKENED','reason':'paired CI invalid; +1.31pp not established independently'},
 {'route':'P6-T1-I01','status':'CLOSURE_SUPPORTED_BY_NON_EVAL_EVIDENCE','reason':'+3pp not met; lifecycle gap limits strength'},
 {'route':'KT01','status':'INSUFFICIENT_EVIDENCE_TO_REASSESS','reason':'R1 invalid, R2 aborted, no valid gameplay'},
 {'route':'NEXTGEN-1A','status':'CLOSURE_EVIDENCE_WEAKENED','reason':'opponent reuse confirmed; qualification not reliable'},
 {'route':'NEXTGEN-1B-A','status':'CLOSURE_STILL_SUPPORTED','reason':'Q screen negative; per-game opponent safe'},
 {'route':'Search/SWA/fusion','status':'CLOSURE_SUPPORTED_BY_NON_EVAL_EVIDENCE','reason':'engine capability/complementarity/offline'}
]},indent=1))
# shortlist
cand={'model_id':'PPO-DETACHED seed20261213-0009','path':str(root/'data/eval_r1_4/formal1/multiseed1_local/seed20261213/txn1/seed20261213-0009_after.pt'),'sha256':sha(root/'data/eval_r1_4/formal1/multiseed1_local/seed20261213/txn1/seed20261213-0009_after.pt'),'why':'only pre-registered detached seed with +1.31pp deterministic point; pairing invalid','positive':'+1.31pp point (paired, invalid CI)','negative':'no independent confirmation; artifact hash differs from report model hash','adapter':'NormalAgent conversion required','v1':'within scope if converted to agent dir','games':'1,600 independent','cost':'local 1-2h','stop':'no +1pp independent point or CI lower <0'}
(D/'reevaluation_shortlist.json').write_text(json.dumps({'candidates':[cand],'count':1},indent=1))
# corrected statistics
(D/'corrected_statistics.json').write_text(json.dumps({'recoveries':[
 {'eval_id':'E01','original':'paired -0.227pp','corrected':'NOT_RECOMPUTED','status':'RECOVERABLE_AS_INDEPENDENT_PENDING'},
 {'eval_id':'E02','original':'paired +1.31pp','corrected':'NOT_RECOMPUTED','status':'RECOVERABLE_AS_INDEPENDENT_PENDING'},
 {'eval_id':'E07','original':'+0.23pp','corrected':'INVALID','status':'NOT_RECOVERABLE'},
 {'eval_id':'E08','original':'none','corrected':'INVALID','status':'NOT_RECOVERABLE'},
 {'eval_id':'E04','original':'qualification','corrected':'INVALID','status':'NOT_RECOVERABLE'}
]},indent=1))
# resource
(D/'resource_usage.json').write_text(json.dumps({'new_games':0,'battle_start':0,'model_forward':0,'optimizer':0,'remote':False,'scanned_checkpoints':models['checkpoint_files'],'unique_checkpoints':models['unique_hashes'],'wall':'NOT_MEASURED','cpu':'NOT_MEASURED','rss':'NOT_MEASURED','concurrency':1},indent=1))
print('wrote JSON')
