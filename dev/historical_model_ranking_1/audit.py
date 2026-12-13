import json,csv,collections,hashlib
from pathlib import Path
root=Path('/home/zhang/code/kaggle/the-pokemon-company');D=root/'data/historical_model_ranking_1';D.mkdir(exist_ok=True)
# model select results
R=json.load(open(root/'data/eval_r1_4/formal1/calibration/results.json'))
by=collections.defaultdict(list);fp=collections.Counter();seats=collections.Counter();bad=0
for x in R:
 s=x.get('seat');res=x.get('result');fp[x.get('first_player')]+=1;seats[s]+=1
 if res in (0,1,2) and s in (0,1):sc=.5 if res==2 else (1.0 if res==s else 0.0)
 else:bad+=1;continue
 by[(x['learner'],x['opponent'])].append(sc)
ms={'games':len(R),'invalid':bad,'first_player':dict(fp),'seat':dict(seats),'cells':len(by),'scores':{f'{k[0]}|{k[1]}':{'n':len(v),'score':sum(v)/len(v)} for k,v in sorted(by.items())},'execution':'cal_worker new SearchAgent/Opp per task; R.Runner; new Opp object','state_isolation':'NO_SHARED_OPP; new per task','model_identity':'manifest hashes present','deck_identity':'manifest hashes present','first_control':'ALL_FIRST_PLAYER_0; seat and first confounded','ranking':'MODEL_DECK_DESCRIPTIVE_ONLY'}
(D/'model_select_audit.json').write_text(json.dumps(ms,indent=1))
# 255-cell detail table
rows=[]
try:
 with open(root/'docs/the-pockmon-battle-choice-detail-strong.csv',encoding='gbk') as f:
  rd=csv.DictReader(f);print('cols',rd.fieldnames)
  for x in rd:rows.append(x)
except Exception as e:print('read err',e)
def get(x,*names):
 for n in names:
  if n in x:return x[n]
 return ''
cells=[]
for x in rows:
 try:n=int(float(get(x,'样本场次','样本量','n_games','n') or 0))
 except:n=0
 drv=get(x,'驾驶员','driver');status=get(x,'状态','status')
 if n==0 or drv=='init':trust='INIT_ONLY_OR_MISSING'
 elif n>=400:trust='RECOVERABLE_TABLE_ONLY'
 elif n>=100:trust='UNVERIFIED_CELL'
 else:trust='MISSING_OR_LOW_N'
 cells.append({'own':get(x,'我方卡组'),'opp':get(x,'对手卡组'),'driver':drv,'win':get(x,'胜率'),'n':n,'status':status,'trust':trust})
ct=collections.Counter(c['trust'] for c in cells)
ml={'rows':len(cells),'trust_counts':dict(ct),'source':'docs/the-pockmon-battle-choice-detail-strong.csv','raw_per_game_available':False,'note':'255-cell choice table, not a global model strength ranking; table n is the only available evidence unit'}
(D/'mixed_league_cell_audit.json').write_text(json.dumps({'model_select':ms,'cells':cells,'summary':ml},indent=1))
# groups/selected hashes
sel=[]
for name in ('cand26c6M','cand0904R1','cand9D6ER4','candf5f8E','candf5f8S','cand7e39S','P6-T1-I01'):
 p=root/'build/agents'/name/'model.pt'
 if p.exists():sel.append({'model_id':name,'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'deck':str(root/'build/agents'/name/'deck.csv'),'deck_sha256':hashlib.sha256((root/'build/agents'/name/'deck.csv').read_bytes()).hexdigest() if (root/'build/agents'/name/'deck.csv').exists() else None})
(D/'model_groups.json').write_text(json.dumps({'unique_parameter_hashes_previous':98,'selected_groups':sel,'note':'model+deck groups; 15x17 is not pure model ranking'},indent=1))
# shortlist 2 exploratory
shortlist={'count':2,'candidates':[
 {'track':'B','model_id':'cand9D6ER4','path':next(x['path'] for x in sel if x['model_id']=='cand9D6ER4'),'sha256':next(x['sha256'] for x in sel if x['model_id']=='cand9D6ER4'),'deck':next(x['deck'] for x in sel if x['model_id']=='cand9D6ER4'),'why':'historical 54.0% mean on 15-cell, 82% vs 7e39, but 31% vs 0904; high variance; first-player fixed0','status':'EXPLORATORY_SCREENING_CANDIDATE'},
 {'track':'B','model_id':'candf5f8E','path':next(x['path'] for x in sel if x['model_id']=='candf5f8E'),'sha256':next(x['sha256'] for x in sel if x['model_id']=='candf5f8E'),'deck':next(x['deck'] for x in sel if x['model_id']=='candf5f8E'),'why':'historical H2H f5f8 strong and same-deck +10.5pp; needs current-panel re-screen','status':'EXPLORATORY_SCREENING_CANDIDATE'}]}
(D/'screening_shortlist.json').write_text(json.dumps(shortlist,indent=1))
print(json.dumps({'model_select':ms['scores'],'first':ms['first_player'],'cell_summary':ml,'sel':sel},indent=1))
