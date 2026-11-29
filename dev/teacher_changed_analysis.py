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


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


BASE = load("base_only", "build/agents/cand26c6M/main.py")
TEACH = load("teacher_v4", "build/agents/teacherSlowkingLoop/main.py")


def h8(ids):
    return hashlib.sha256(",".join(str(x) for x in sorted(ids)).encode()).hexdigest()[:8]


MY = h8([int(x) for x in open("decks/pool_field/slowpoke_slowking__26c6.csv") if x.strip()])
LOOP = set()
for line in open("data/26c6_loop_frames.jsonl", encoding="utf-8"):
    r = json.loads(line)
    LOOP.add((r["file"], int(r["step"]), int(r["seat"])))


def typ(o):
    return int(o.get("type", -1)) if o else -1


c = Counter()
for f in sorted(glob.glob("epsoide_26c6_all/*.json"))[:50]:
    d = json.load(open(f, encoding="utf-8"))
    ds = decks_of(d.get("steps") or [])
    mine = [i for i, v in ds.items() if len(v) == 60 and h8(v) == MY]
    if not mine:
        continue
    me = mine[0]
    BASE.agent({"select": None})
    TEACH.agent({"select": None})
    for t, j, obs, act in iter_decisions(d.get("steps") or []):
        if j != me or not act:
            continue
        opts = (obs.get("select") or {}).get("option") or []
        b = BASE.agent(obs)
        te = TEACH.agent(obs)
        if not b or not te:
            continue
        bi = int(b[0]); ti = int(te[0])
        if bi == ti:
            c["same"] += 1
            continue
        c["changed"] += 1
        human = [opts[i] for i in act if 0 <= i < len(opts)]
        if not human:
            continue
        h = human[0]
        bok = typ(opts[bi]) == typ(h)
        tok = typ(opts[ti]) == typ(h)
        key = "fixed" if (not bok and tok) else ("broke" if (bok and not tok) else "both_wrong")
        c[key] += 1
        c[f"{key}_loop" if (f, t, me) in LOOP else f"{key}_other"] += 1
        c[f"{key}_cat_t{typ(opts[ti])}_h{typ(h)}"] += 1

print(dict(c))
for k in ("changed", "fixed", "broke", "both_wrong", "fixed_loop", "broke_loop"):
    print(k, c[k])
for k, v in sorted(c.items(), key=lambda kv: -kv[1]):
    if k.startswith(("fixed_cat", "broke_cat")):
        print(k, v)
