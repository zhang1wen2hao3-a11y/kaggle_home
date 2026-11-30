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


def h8(ids):
    return hashlib.sha256(",".join(str(x) for x in sorted(ids)).encode()).hexdigest()[:8]


MY = h8([int(x) for x in open(ROOT + "/slowpoke_slowking__26c6.csv") if x.strip()])
agent = SearchAgent(ROOT + "/cand26c6M/model.pt", ROOT + "/cand26c6M/deck.csv",
                    cfg=None, device="cpu", data_dir=ROOT + "/cand26c6M", temp=0.0)
HORIZON = int(os.environ.get("ROLL_HORIZON", "30"))
LIMIT = int(os.environ.get("ROLL_STATES", "50"))
c = {"states": 0, "labels": 0, "err": 0}
out = open("/root/autodl-tmp/beam_eval/long_labels.jsonl", "w", encoding="utf-8")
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
                    q, term = agent._rollout(st, me, agent._sim_trackers(me, det[1]), HORIZON, stop_turn=None)
                finally:
                    search_end()
                out.write(json.dumps({
                    "file": f, "step": t, "seat": me, "turn": obs["current"]["turn"],
                    "action": a, "type": types[a], "q": float(q), "terminal": bool(term),
                    "horizon": HORIZON,
                }, ensure_ascii=False) + "\n")
                c["labels"] += 1
            c["states"] += 1
        except Exception:
            c["err"] += 1
out.close()
print(json.dumps(c))
