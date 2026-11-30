import glob
import hashlib
import json
import os
import sys

ROOT = os.environ.get("PTGC_ROOT", "/root/autodl-tmp/ptcg")
for p in (ROOT + "/port_plain", ROOT, ROOT + "/cand26c6M"):
    if p not in sys.path:
        sys.path.insert(0, p)
sys.path.insert(0, "/root/autodl-tmp/beam_eval")

from framework.replay import decks_of, iter_decisions  # noqa: E402
from ptcg.rl.search_agent import SearchAgent, search_begin_raw, search_end, search_step_raw  # noqa: E402

ATTACK = 13


def h8(ids):
    return hashlib.sha256(",".join(str(x) for x in sorted(ids)).encode()).hexdigest()[:8]


MY = h8([int(x) for x in open(ROOT + "/slowpoke_slowking__26c6.csv") if x.strip()])


def rollout_return(agent, st, me, trs, horizon=60):
    obs = st["observation"]
    attacks = 0
    for _ in range(horizon):
        cur = obs.get("current")
        if cur is None:
            break
        if cur.get("result") != -1:
            return agent._terminal(cur, me)[0]
        seat = cur["yourIndex"]
        trs[seat].update(obs)
        sel = obs["select"]
        fa = agent._forced(sel)
        ans = fa if fa is not None else agent._decompose(obs, trs[seat], 0, sample=True, temp=1.0)
        opts = sel.get("option") or []
        if seat == me:
            for i in ans:
                if 0 <= i < len(opts) and int(opts[i].get("type", -1)) == ATTACK:
                    attacks += 1
                    break
        try:
            st = search_step_raw(st["searchId"], ans)
        except RuntimeError:
            if ans:
                break
            st = search_step_raw(st["searchId"], [0])
        obs = st["observation"]
    cur = obs.get("current") or {}
    players = cur.get("players") or [{}, {}]
    my_prize = len(players[me].get("prize") or [])
    opp_prize = len(players[1 - me].get("prize") or [])
    my_taken = 6 - my_prize
    opp_taken = 6 - opp_prize
    return 0.7 * (my_taken - opp_taken) / 6.0 + 0.3 * min(attacks, 2) / 2.0


agent = SearchAgent(ROOT + "/cand26c6M/model.pt", ROOT + "/cand26c6M/deck.csv",
                    cfg=None, device="cpu", data_dir=ROOT + "/cand26c6M", temp=0.0)
LIMIT = int(os.environ.get("ROLL_STATES", "50"))
c = {"states": 0, "labels": 0, "err": 0}
out = open("/root/autodl-tmp/beam_eval/reward_labels.jsonl", "w", encoding="utf-8")
for f in sorted(glob.glob("/root/autodl-tmp/beam_eval/replays/*.json"))[:20]:
    if c["states"] >= LIMIT:
        break
    d = json.load(open(f, encoding="utf-8"))
    ds = decks_of(d.get("steps") or [])
    mine = [i for i, v in ds.items() if len(v) == 60 and h8(v) == MY]
    if not mine:
        continue
    me = mine[0]
    agent.agent({"select": None})
    for t, j, obs, act in iter_decisions(d.get("steps") or []):
        if j != me or not act or c["states"] >= LIMIT:
            continue
        sel = obs.get("select") or {}
        if int(sel.get("type", -1)) != 0:
            continue
        opts = sel.get("option") or []
        if len(opts) < 2 or int(sel.get("minCount", 0)) != 1 or int(sel.get("maxCount", 0)) != 1:
            continue
        types = [int(o.get("type", -1)) for o in opts]
        if 13 not in types or 7 not in types:
            continue
        bp = agent.agent(obs)
        if not bp:
            continue
        cand = {int(act[0]), int(bp[0]), types.index(13), types.index(7)}
        try:
            det = agent._determinize(obs)
            for a in sorted(cand):
                root = search_begin_raw(obs, *det[0])
                try:
                    st = search_step_raw(root["searchId"], [a])
                    q = rollout_return(agent, st, me, agent._sim_trackers(me, det[1]))
                finally:
                    search_end()
                out.write(json.dumps({
                    "file": f, "step": t, "seat": me, "turn": obs["current"]["turn"],
                    "action": a, "type": types[a], "q": float(q),
                }, ensure_ascii=False) + "\n")
                c["labels"] += 1
            c["states"] += 1
        except Exception:
            c["err"] += 1
out.close()
print(json.dumps(c))
