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


def cat(o):
    return int(o.get("type", -1)) if o else -1


def run(files):
    c = Counter()
    for f in files:
        d = json.load(open(f, encoding="utf-8"))
        ds = decks_of(d.get("steps") or [])
        mine = [i for i, v in ds.items() if len(v) == 60 and h8(v) == MY]
        if not mine:
            continue
        me = mine[0]
        T.agent({"select": None})
        for t, j, obs, act in iter_decisions(d.get("steps") or []):
            if j != me or not act:
                continue
            opts = (obs.get("select") or {}).get("option") or []
            pred = T.agent(obs)
            if not pred:
                continue
            human = [opts[i] for i in act if 0 <= i < len(opts)]
            pp = opts[int(pred[0])] if 0 <= int(pred[0]) < len(opts) else None
            hh = human[0] if human else None
            loop = (f, t, me) in LOOP
            c["loop" if loop else "other"] += 1
            c["exact_loop" if loop else "exact_other"] += int(pp is not None and hh is not None and int(pred[0]) in act)
            c["cat_loop" if loop else "cat_other"] += int(cat(pp) == cat(hh))
    return c


if __name__ == "__main__":
    files = sorted(glob.glob("epsoide_26c6_all/*.json"))[:100]
    c = run(files)
    print(dict(c))
    for k in ("loop", "other"):
        n = c[k]
        print(k, n, "exact", f"{c['exact_'+k]/max(n,1)*100:.1f}%", "cat", f"{c['cat_'+k]/max(n,1)*100:.1f}%")
