import glob
import hashlib
import importlib.util
import json
import sys
from collections import Counter

sys.path.insert(0, "build/port_plain")
sys.path.insert(0, ".")
sys.path.insert(0, "build/agents/teacherSlowkingLoop")
from framework.replay import decks_of, iter_decisions  # noqa: E402

spec = importlib.util.spec_from_file_location("teacher", "build/agents/teacherSlowkingLoop/main.py")
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)


def h8(ids):
    return hashlib.sha256(",".join(str(x) for x in sorted(ids)).encode()).hexdigest()[:8]


MY = h8([int(x) for x in open("decks/pool_field/slowpoke_slowking__26c6.csv") if x.strip()])
LOOP = set()
for line in open("data/26c6_loop_frames.jsonl", encoding="utf-8"):
    r = json.loads(line)
    LOOP.add((r["file"], int(r["step"]), int(r["seat"])))


def typ(o):
    return int(o.get("type", -1)) if o else -1


def name(o, obs, seat):
    if not o:
        return "-"
    for k in ("cardId", "card_id", "id"):
        if o.get(k) is not None:
            return f"c{o[k]}"
    if typ(o) in (7, 9, 10):
        try:
            return f"c{(obs['current']['players'][seat]['hand'])[int(o['index'])]['id']}"
        except Exception:
            pass
    return f"t{typ(o)}"


c = Counter()
examples = Counter()
for f in sorted(glob.glob("epsoide_26c6_all/*.json"))[:100]:
    d = json.load(open(f, encoding="utf-8"))
    ds = decks_of(d.get("steps") or [])
    mine = [i for i, v in ds.items() if len(v) == 60 and h8(v) == MY]
    if not mine:
        continue
    me = mine[0]
    T.agent({"select": None})
    for t, j, obs, act in iter_decisions(d.get("steps") or []):
        if j != me or not act or (f, t, me) not in LOOP:
            continue
        opts = (obs.get("select") or {}).get("option") or []
        pred = T.agent(obs)
        if not pred:
            continue
        p = opts[int(pred[0])] if 0 <= int(pred[0]) < len(opts) else None
        h = [opts[i] for i in act if 0 <= i < len(opts)]
        h = h[0] if h else None
        if typ(p) == typ(h):
            c[f"same_t{typ(p)}"] += 1
        else:
            key = f"t{typ(p)}->h{typ(h)}"
            c[key] += 1
            examples[(name(p, obs, me), name(h, obs, me), key)] += 1
print("loop_frames", sum(c.values()))
for k, v in c.most_common(15):
    print(f"{k:20s} {v}")
print("--- examples")
for (p, h, k), v in examples.most_common(15):
    print(f"{k:20s} teacher={p:8s} human={h:8s} n={v}")
