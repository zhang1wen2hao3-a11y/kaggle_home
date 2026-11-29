import glob
import hashlib
import json
import sys
from collections import Counter

sys.path.insert(0, "build/port_plain")
sys.path.insert(0, ".")
from framework.replay import decks_of, iter_decisions  # noqa: E402
from cg.api import all_attack  # noqa: E402
from ptcg.tracker import InfoTracker  # noqa: E402

SLOWKING = 163
DMG = {a.attackId: float(a.damage or 0) for a in all_attack()}
TOP = {1188, 1248}
PREP = {1121, 1152, 1227, 1194}
REC = {1097, 1146}


def h8(ids):
    return hashlib.sha256(",".join(str(x) for x in sorted(ids)).encode()).hexdigest()[:8]


MY = h8([int(x) for x in open("decks/pool_field/slowpoke_slowking__26c6.csv") if x.strip()])


def cid(o, obs, seat):
    for k in ("cardId", "card_id", "id"):
        if o.get(k) is not None:
            return int(o[k])
    if int(o.get("type", -1)) not in (7, 9, 10):
        return None
    try:
        p = (obs.get("current") or {}).get("players")[seat]
        return int((p.get("hand") or [])[int(o["index"])]["id"])
    except Exception:
        return None


def decks_any(steps):
    ds = decks_of(steps)
    if len(ds) >= 2:
        return ds
    if steps:
        for j, ent in enumerate(steps[0] or []):
            act = (ent or {}).get("action")
            if act and len(act) == 60 and all(isinstance(x, int) for x in act):
                ds[j] = list(act)
    return ds


def slow(obs, me):
    p = (obs.get("current") or {}).get("players")[me] or {}
    return any(pk and pk.get("id") == SLOWKING for pk in (p.get("active") or []) + (p.get("bench") or []))


def run(files):
    c = Counter()
    for f in files:
        try:
            d = json.load(open(f, encoding="utf-8"))
            ds = decks_any(d.get("steps") or [])
            mine = [i for i, v in ds.items() if len(v) == 60 and h8(v) == MY]
            if not mine:
                continue
            me = mine[0]
            tr = InfoTracker(ds[me])
            turns = {}
            last = None
            my_turn = 0
            for t, j, obs, act in iter_decisions(d.get("steps") or []):
                if j != me or not act:
                    continue
                turn = (obs.get("current") or {}).get("turn")
                if turn != last:
                    last = turn
                    my_turn += 1
                tr.update(obs)
                r = turns.setdefault(my_turn, {"slow": False, "avail": False, "done": False,
                                               "prep_avail": False, "prep_taken": False})
                r["slow"] |= slow(obs, me)
                opts = (obs.get("select") or {}).get("option") or []
                chosen = [opts[i] for i in act if 0 <= i < len(opts)]
                ids = [cid(o, obs, me) for o in opts]
                cids = [cid(o, obs, me) for o in chosen]
                if any(int(o.get("type", -1)) == 13 and DMG.get(int(o.get("attackId") or 0), 0) > 0 for o in opts):
                    r["avail"] = True
                if any(int(o.get("type", -1)) == 13 and DMG.get(int(o.get("attackId") or 0), 0) > 0 for o in chosen):
                    r["done"] = True
                if any(x in PREP or x in TOP for x in ids):
                    r["prep_avail"] = True
                if any(x in PREP or x in TOP for x in cids):
                    r["prep_taken"] = True
            if not any(r["slow"] for r in turns.values()):
                continue
            c["games_slow"] += 1
            for k, r in turns.items():
                if not r["slow"]:
                    continue
                c["turns"] += 1
                c["avail"] += int(r["avail"])
                c["done"] += int(r["done"])
                if r["prep_avail"]:
                    c["prep_avail"] += 1
                    c["prep_taken"] += int(r["prep_taken"])
                if r["prep_taken"] and turns.get(k + 1, {}).get("done"):
                    c["prep_to_attack"] += 1
                if r["done"] and turns.get(k + 1, {}).get("done"):
                    c["consecutive"] += 1
            p = (obs.get("current") or {}).get("players")[me] or {}
            c["prizes"] += max(0, 6 - len(p.get("prize") or []))
        except Exception as e:
            print("ERR", f, repr(e))
    return c


if __name__ == "__main__":
    files = sorted(glob.glob(sys.argv[1] + "/*.json"))
    c = run(files)
    print(dict(c))
    print("attack_reachability", f"{c['avail']/max(c['turns'],1)*100:.1f}%")
    print("prep_execution", f"{c['prep_taken']/max(c['prep_avail'],1)*100:.1f}%")
    print("prep_to_attack", f"{c['prep_to_attack']/max(c['prep_taken'],1)*100:.1f}%")
    print("consecutive_attack", f"{c['consecutive']/max(c['done'],1)*100:.1f}%")
    print("prize_per_slowking_game", f"{c['prizes']/max(c['games_slow'],1):.2f}")
