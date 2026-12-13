import json,hashlib,random
from pathlib import Path
root=Path('/home/zhang/code/kaggle/the-pokemon-company');D=root/'data/existing_model_screening_1'
if D.exists():raise SystemExit('DIR_EXISTS')
D.mkdir(parents=True)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
models={
 'A':('cand0904R1','build/agents/cand0904R1'),
 'B':('cand26c6M','build/agents/cand26c6M'),
 'C':('cand9D6ER4','build/agents/cand9D6ER4'),
 'D':('candf5f8E','build/agents/candf5f8E'),
}
opps=['cand7e39S','candE1D7R4','cand9D6ER4','cand3EAAR1']
asset={}
for k,(name,rel) in models.items():
 p=root/rel;asset[k]={'model_id':name,'model_path':str(p/'model.pt'),'model_sha256':sha(p/'model.pt'),'deck_path':str(p/'deck.csv'),'deck_sha256':sha(p/'deck.csv')}
for o in opps:
 p=root/'build/agents'/o;asset[o]={'model_id':o,'model_path':str(p/'model.pt'),'model_sha256':sha(p/'model.pt'),'deck_path':str(p/'deck.csv'),'deck_sha256':sha(p/'deck.csv')}
# qualify: one each model x opp x cell
qtasks=[]
for mk in models:
 for oi,o in enumerate(opps):
  for seat in (0,1):
   for first in (0,1):
    tid=f'qual-{mk}-{oi}-{seat}{first}'
    qtasks.append({'task_id':tid,'phase':'canary','model_key':mk,'model_id':models[mk][0],'model_path':asset[mk]['model_path'],'model_sha256':asset[mk]['model_sha256'],'deck_path':asset[mk]['deck_path'],'deck_sha256':asset[mk]['deck_sha256'],'opponent_id':o,'opponent_path':asset[o]['model_path'],'opponent_sha256':asset[o]['model_sha256'],'opponent_deck_path':asset[o]['deck_path'],'opponent_deck_sha256':asset[o]['deck_sha256'],'seat':seat,'planned_first':first,'worker_id':0,'order':len(qtasks)})
# formal 50/cell, random order, 16 workers
ftasks=[]
for mk in models:
 for oi,o in enumerate(opps):
  for seat in (0,1):
   for first in (0,1):
    for i in range(50):
     tid=f'screen-{mk}-{oi}-{seat}{first}-{i:02d}'
     ftasks.append({'task_id':tid,'phase':'formal','model_key':mk,'model_id':models[mk][0],'model_path':asset[mk]['model_path'],'model_sha256':asset[mk]['model_sha256'],'deck_path':asset[mk]['deck_path'],'deck_sha256':asset[mk]['deck_sha256'],'opponent_id':o,'opponent_path':asset[o]['model_path'],'opponent_sha256':asset[o]['model_sha256'],'opponent_deck_path':asset[o]['deck_path'],'opponent_deck_sha256':asset[o]['deck_sha256'],'seat':seat,'planned_first':first,'order':len(ftasks)})
rng=random.Random(20261220);rng.shuffle(ftasks)
for i,t in enumerate(ftasks):t['order']=i;t['worker_id']=i%16
tasks=qtasks+ftasks
manifest={'experiment':'EXISTING-MODEL-SCREENING-1','design':'independent_game','models':models,'assets':asset,'opponents':opps,'cells':{'seat':[0,1],'first':[0,1]},'formal_games':3200,'qualification_games':64,'reserve':32,'total_budget':3296,'global_baseline':5214,'global_cap':8510,'seed':20261220,'tasks':tasks}
(D/'tasks.json').write_text(json.dumps(tasks,indent=1))
protocol={'experiment':'EXISTING-MODEL-SCREENING-1','design':'independent_game','paired':False,'initial_state_verified':False,'primary_metric':'draw-half score, four opponents equal','thresholds':{'screen_positive_delta_pp':3.0,'two_opponents_positive':True,'matchup_risk_pp':-10.0},'models':asset,'opponents':opps,'formal_games':3200,'qualification_games':64,'limits':{'canary':64,'formal':3200,'reserve':32,'total':3296,'forward':0,'optimizer':0},'manifest_hash':hashlib.sha256(json.dumps(manifest,sort_keys=True).encode()).hexdigest(),'stop_rules':['any qualification error','actual_first mismatch','seat1 all-win anomaly','budget violation']}
(D/'protocol.json').write_text(json.dumps(protocol,indent=1))
(D/'asset_manifest.json').write_text(json.dumps(asset,indent=1))
(D/'global_ledger.jsonl').write_text(json.dumps({'event':'INIT','historical_start':5214,'note':'screening stage ledger; historical global count 5214'})+'\n')
print(json.dumps({'tasks':len(tasks),'qual':len(qtasks),'formal':len(ftasks),'manifest_hash':protocol['manifest_hash']},indent=1))
