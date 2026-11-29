import glob
import hashlib
import json
import os
import sys
from collections import Counter

sys.path.insert(0, ".")
from framework.replay import decks_of  # noqa: E402


def h8(ids):
    return hashlib.sha256(",".join(str(x) for x in sorted(ids)).encode()).hexdigest()[:8]


MY = h8([int(x) for x in open("decks/pool_field/slowpoke_slowking__26c6.csv") if x.strip()])
rows = []
for f in sorted(glob.glob("epsoide_search_probe/*.json")):
    try:
        d = json.load(open(f, encoding="utf-8"))
        ds = decks_of(d.get("steps") or [])
        mine = [i for i, v in ds.items() if len(v) == 60 and h8(v) == MY]
        if not mine:
            continue
        me = mine[0]
        win = d["rewards"][me] > d["rewards"][1 - me]
        empty = 0
        for row in d.get("steps") or []:
            for cell in row:
                sel = ((cell or {}).get("observation") or {}).get("select")
                if sel is not None and len(sel.get("option") or []) == 0:
                    empty += 1
        rows.append((len(d.get("steps") or []), int(win), empty, f))
    except Exception as e:
        print("ERR", f, repr(e))
print("games", len(rows), "wins", sum(r[1] for r in rows))
lens = sorted(r[0] for r in rows)
print("steps min/median/max", lens[0] if lens else 0, lens[len(lens)//2] if lens else 0, lens[-1] if lens else 0)
print("games_with_empty_select", sum(1 for r in rows if r[2] > 0), "total_empty", sum(r[2] for r in rows))
for r in rows[:5]:
    print(r)
