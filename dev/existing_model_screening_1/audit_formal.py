import json,collections,hashlib
from pathlib import Path
D=Path('/home/zhang/code/kaggle/the-pokemon-company/data/existing_model_screening_1');W=D/'run/work'
T={t['task_id']:t for t in json.load(open(D/'tasks.json'))}
rows=[];bad=[]
for p in W.glob('screen-*/result.json'):
 try:r=json.loads(p.read_text())
 except Exception as e:bad.append((str(p),repr(e)));continue
 rows.append(r)
ids=[r['game_id'] for r in rows]
counts=collections.Counter((r['model_key'],r['opponent_id'],r['planned_seat'],r['planned_first']) for r in rows)
out={'planned':3200,'result_files':len(rows),'unique_game_ids':len(set(ids)),'duplicate_ids':len(ids)-len(set(ids)),'status':dict(collections.Counter(r.get('status') for r in rows)),'invalid':sum(1 for r in rows if r.get('status')!='COMPLETED'),'first_mismatch':sum(1 for r in rows if r.get('actual_first')!=r.get('planned_first')),'seat_mismatch':sum(1 for r in rows if r.get('actual_seat')!=r.get('planned_seat')),'reset_bad':sum(1 for r in rows if not (r.get('reset_evidence',{}).get('learner_reset')==1 and r.get('reset_evidence',{}).get('opponent_reset')==1)),'no_actions':sum(1 for r in rows if int(r.get('learner_actions') or 0)<=0),'model_control':dict(collections.Counter(r.get('model_control') for r in rows)),'model_counts':dict(collections.Counter(r.get('model_key') for r in rows)),'opponent_counts':dict(collections.Counter(r.get('opponent_id') for r in rows)),'cell_counts':{str(k):v for k,v in sorted(collections.Counter((r.get('planned_seat'),r.get('planned_first')) for r in rows).items())},'all_cell_50':all(v==50 for v in counts.values()) and len(counts)==64,'model_hash_match':all(r.get('model_sha256')==T[r['game_id']]['model_sha256'] for r in rows),'opp_hash_match':all(r.get('opponent_sha256')==T[r['game_id']]['opponent_sha256'] for r in rows),'deck_hash_match':all(r.get('deck_sha256')==T[r['game_id']]['deck_sha256'] for r in rows),'opp_deck_hash_match':all(r.get('opponent_deck_sha256')==T[r['game_id']]['opponent_deck_sha256'] for r in rows),'steps_min':min((r.get('steps') or 0) for r in rows),'steps_max':max((r.get('steps') or 0) for r in rows),'steps_mean':sum((r.get('steps') or 0) for r in rows)/len(rows),'wall_sum_s':sum(float(r.get('wall_s') or 0) for r in rows),'bad_files':bad}
# budget/global
def events(p):
 return [json.loads(l) for l in Path(p).read_text().splitlines() if l.strip()]
b=events(D/'run/budget.jsonl');g=events(D/'global_ledger.jsonl')
out['budget']={'reserve':collections.Counter(x.get('phase') for x in b if x.get('event')=='RESERVE'),'start':sum(1 for x in b if x.get('event')=='START'),'end_completed':sum(1 for x in b if x.get('event')=='END' and x.get('status')=='COMPLETED'),'end_error':sum(1 for x in b if x.get('event')=='END' and x.get('status')!='COMPLETED'),'global_reserved':sum(1 for x in g if x.get('event')=='RESERVE'),'global_total':5214+sum(int(x.get('units',1)) for x in g if x.get('event')=='RESERVE')}
out['pass']=out['result_files']==3200 and out['unique_game_ids']==3200 and out['invalid']==0 and out['first_mismatch']==0 and out['seat_mismatch']==0 and out['reset_bad']==0 and out['no_actions']==0 and out['all_cell_50'] and out['model_hash_match'] and out['opp_hash_match'] and out['deck_hash_match'] and out['opp_deck_hash_match']
(D/'integrity_audit.json').write_text(json.dumps(out,indent=1));print(json.dumps({k:v for k,v in out.items() if k not in ('cell_counts',)},indent=1))
