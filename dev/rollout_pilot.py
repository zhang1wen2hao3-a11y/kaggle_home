import glob
import hashlib
import json
import os
import sys
from collections import Counter, defaultdict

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
hard = {}
for line in open("/root/autodl-tmp/beam_eval/hard_frames.jsonl", encoding="utf-8"):
    r = json.loads(line)
    hard[(r["file"], int(r["step"]), int(r["seat"]))] = r
rows = list(hard.values())[:100]
by_file = defaultdict(list)
for r in rows:
    by_file[r["file"]].append(r)
agent = SearchAgent(ROOT + "/cand26c6M/model.pt", ROOT + "/cand26c6M/deck.csv",
                    cfg=None, device="cpu", data_dir=ROOT + "/cand26c6M", temp=0.0)
c = Counter()
out = open("/root/autodl-tmp/beam_eval/rollout_labels.jsonl", "w", encoding="utf-8")
for f, rs in by_file.items():
    d = json.load(open(f, encoding="utf-8"))
    agent.agent({"select": None})
    rs = {int(r["step"]): r for r in rs}
    for t, j, obs, act in iter_decisions(d.get("steps") or []):
        if t not in rs:
            continue
        r = rs[t]
        agent.agent(obs)
        sel = obs.get("select") or {}
        opts = sel.get("option") or []
        acts = sorted(set([int(r["base"]), int(r["human"])]))
        try:
            det = agent._determinize(obs)
            for a in acts:
                if not (0 <= a < len(opts)):
                    continue
                root = search_begin_raw(obs, *det[0])
                try:
                    st = search_step_raw(root["searchId"], [a])
                    trs = agent._sim_trackers(int(r["seat"]), det[1])
                    q, term = agent._rollout(st, int(r["seat"]), trs, 8, stop_turn=int(obs["current"]["turn"]))
                finally:
                    search_end()
                out.write(json.dumps({
                    "file": f, "step": t, "seat": r["seat"], "turn": r["turn"],
                    "action": a, "type": int(opts[a].get("type", -1)),
                    "q": float(q), "terminal": bool(term),
                }, ensure_ascii=False) + "\n")
                c["labels"] += 1
        except Exception:
            c["err"] += 1
out.close()
print(json.dumps(dict(c)))
