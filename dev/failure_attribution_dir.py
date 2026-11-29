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
ATTACK_DMG = {a.attackId: float(a.damage or 0) for a in all_attack()}
TOP = {1188, 1248}
PREP = {1121, 1152, 1227, 1194}


def h8(ids):
    return hashlib.sha256(",".join(str(x) for x in sorted(ids)).encode()).hexdigest()[:8]


MY = h8([int(x) for x in open("decks/pool_field/slowpoke_slowking__26c6.csv") if x.strip()])


def cid(o, obs, seat):
    for k in ("cardId", "card_id", "id"):
        if o.get(k) is not None:
            return int(o[k])
    if int(o.get("type", -1)) not in (7, 10):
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
                rec = turns.setdefault(my_turn, {"slow": False, "avail": False, "done": False,
                                                 "top": False, "prep_after": False, "energy0": None})
                rec["slow"] |= slow(obs, me)
                rec["top"] |= bool(tr.top_ids)
                p = (obs.get("current") or {}).get("players")[me] or {}
                a = (p.get("active") or [None])[0]
                if rec["energy0"] is None:
                    rec["energy0"] = len((a or {}).get("energies") or [])
                opts = (obs.get("select") or {}).get("option") or []
                chosen = [opts[i] for i in act if 0 <= i < len(opts)]
                if any(int(o.get("type", -1)) == 13 and ATTACK_DMG.get(int(o.get("attackId") or 0), 0) > 0 for o in opts):
                    rec["avail"] = True
                if any(int(o.get("type", -1)) == 13 and ATTACK_DMG.get(int(o.get("attackId") or 0), 0) > 0 for o in chosen):
                    rec["done"] = True
                if rec["top"] and any(cid(o, obs, me) in PREP for o in chosen):
                    rec["prep_after"] = True
            for k, r in turns.items():
                if not r["slow"]:
                    continue
                c["turns"] += 1
                if r["done"]:
                    c["success"] += 1
                    continue
                c["fail"] += 1
                if r["avail"]:
                    c["legal_not_taken"] += 1
                elif not r["top"]:
                    c["no_top"] += 1
                elif r["prep_after"]:
                    c["top_disrupted"] += 1
                elif r["energy0"] == 0:
                    c["energy0"] += 1
                else:
                    c["resource_or_planning"] += 1
        except Exception as e:
            print("ERR", f, repr(e))
    return c


if __name__ == "__main__":
    files = sorted(glob.glob(sys.argv[1] + "/*.json"))
    c = run(files)
    print(dict(c))
    print("fail_rate", f"{c['fail']/max(c['turns'],1)*100:.1f}%")
    for k in ("legal_not_taken", "no_top", "top_disrupted", "energy0", "resource_or_planning"):
        print(k, c[k], f"{c[k]/max(c['fail'],1)*100:.1f}%")
