import sys,json,time,hashlib,os
from pathlib import Path
ROOT=Path('/home/zhang/code/kaggle/the-pokemon-company');sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'dev'));sys.path.insert(0,str(ROOT/'build/port_plain'))
import torch;torch.set_num_threads(1)
import ppo3_runner as R
from ptcg.tracker import InfoTracker
from eval_infra.contracts import BudgetController,GameSession,score_from_winner,InfraError

class Agent:
    def __init__(self,model,deck):
        self.sa=R.SearchAgent(str(model),str(deck),cfg=None,device='cpu',data_dir=str(Path(deck).parent),temp=0.0)
        self.deck=list(self.sa.deck);self.actions=[]
    def reset_state(self):
        self.sa.tracker=InfoTracker(self.deck)
        for n in ('forced_run','attack_seen'):
            if hasattr(self.sa,n):setattr(self.sa,n,0 if n=='forced_run' else False)
        if hasattr(self.sa,'_top_vec'):self.sa._top_vec=None
        if hasattr(self.sa,'logs'):self.sa.logs=[]
        self.actions=[]
    def deck_request(self):
        self.sa.tracker=InfoTracker(self.deck)
        if hasattr(self.sa,'forced_run'):self.sa.forced_run=0
        if hasattr(self.sa,'attack_seen'):self.sa.attack_seen=False
        return list(self.deck)
    def _act(self,obs):
        sel=obs.get('select');cur=obs.get('current') or {}
        a=self.sa.agent(obs)
        if not isinstance(a,list):a=list(a)
        rec={'turn':cur.get('turn'),'select_type':sel.get('type') if sel else None,'options_len':len(sel.get('option') or []) if sel else 0,'action':a,'proposed_action':a,'submitted_action':a,'control_path':'MODEL_CONTROLLED'}
        self.actions.append(rec)
        return a,rec

class Learner(Agent):
    def act(self,obs):
        return self._act(obs)

class Opponent(Agent):
    def act(self,obs):
        return self._act(obs)[0]

def run_task(task,run_dir,phase,limits,global_path):
    gid=task['task_id'];d=Path(run_dir)/'work'/gid;d.mkdir(parents=True,exist_ok=False)
    R.D=d;R.RAW=d/'raw';R.RAW.mkdir(exist_ok=True)
    bc=BudgetController(Path(run_dir)/'budget.jsonl',limits,global_path=global_path,global_start=5214,run_id='SCREEN1')
    class Ctl:
        def __init__(self):self.gid=None
        def authorize(self,g):
            # global fuse: count all RESERVE entries in this stage global ledger
            try:
                rows=[json.loads(l) for l in Path(global_path).read_text().splitlines() if l.strip()]
                used=sum(int(x.get('units',0)) for x in rows if x.get('event')=='RESERVE')
            except Exception:used=0
            if 5214+used+1>8510:raise RuntimeError('GLOBAL_FUSE')
            bc.reserve(phase,g);bc.start(g);self.gid=g
        def finish(self,status='COMPLETED'):bc.finish(self.gid,status)
    ctl=Ctl();learner=Learner(task['model_path'],task['deck_path']);opp=Opponent(task['opponent_path'],task['opponent_deck_path'])
    gs=GameSession(learner,opp,gid);reset=gs.start()
    t0=time.time()
    try:
        r=R.one(gid,0,learner,opp,False,ctl,assigned_seat=task['seat'],worker_id=task['worker_id'],planned_first=task['planned_first'])
        if int(r.get('first_player',-1))!=int(task['planned_first']):raise RuntimeError(f'first mismatch actual={r.get("first_player")}')
        score=score_from_winner(int(r['result']),int(task['seat']))
        status='COMPLETED';err=None
        ctl.finish('COMPLETED')
    except Exception as e:
        status='ERROR';err=repr(e);r={'game_id':gid,'result':None,'reward':None,'first_player':None,'steps':None};score=None
        try:ctl.finish('ERROR')
        except Exception:pass
    gs.finish(status)
    # write action sidecar; accepted is action after valid terminal
    with open(d/'actions.jsonl','w') as f:
        for x in learner.actions:f.write(json.dumps(x)+'\n')
    rec={'game_id':gid,'phase':phase,'model_key':task['model_key'],'model_id':task['model_id'],'model_sha256':task['model_sha256'],'deck_sha256':task['deck_sha256'],'opponent_id':task['opponent_id'],'opponent_sha256':task['opponent_sha256'],'opponent_deck_sha256':task['opponent_deck_sha256'],'worker_id':task['worker_id'],'execution_order':task['order'],'planned_seat':task['seat'],'actual_seat':r.get('assigned_seat'),'planned_first':task['planned_first'],'actual_first':r.get('first_player'),'result':r.get('result'),'score':score,'status':status,'invalid_reason':err,'steps':r.get('steps'),'reset_evidence':reset,'learner_actions':len(learner.actions),'model_control':'MODEL_CONTROLLED','wall_s':round(time.time()-t0,3)}
    tmp=d/'result.json.tmp';tmp.write_text(json.dumps(rec,indent=1)+'\n');os.replace(tmp,d/'result.json')
    return rec
