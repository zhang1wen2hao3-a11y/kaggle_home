import glob
import hashlib
import json
import sys
from collections import Counter, defaultdict

sys.path.insert(0, "build/port_plain")
sys.path.insert(0, ".")
from framework.replay import decks_of, iter_decisions  # noqa: E402
from cg.api import all_attack  # noqa: E402
from ptcg.tracker import InfoTracker  # noqa: E402

SLOWKING = 163
ATTACK_DMG = {a.attackId: float(a.damage or 0) for a in all_attack()}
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
    rows = defaultdict(Counter)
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
                                               "top": False, "energy0": None,
                                               "prep_avail": False, "prep_taken": False,
                                               "rec_avail": False})
                r["slow"] |= slow(obs, me)
                r["top"] |= bool(tr.top_ids)
                p = (obs.get("current") or {}).get("players")[me] or {}
                a = (p.get("active") or [None])[0]
                if r["energy0"] is None:
                    r["energy0"] = len((a or {}).get("energies") or [])
                opts = (obs.get("select") or {}).get("option") or []
                chosen = [opts[i] for i in act if 0 <= i < len(opts)]
                ids = [cid(o, obs, me) for o in opts]
                cids = [cid(o, obs, me) for o in chosen]
                if any(int(o.get("type", -1)) == 13 and ATTACK_DMG.get(int(o.get("attackId") or 0), 0) > 0 for o in opts):
                    r["avail"] = True
                if any(int(o.get("type", -1)) == 13 and ATTACK_DMG.get(int(o.get("attackId") or 0), 0) > 0 for o in chosen):
                    r["done"] = True
                if any(x in PREP or x in TOP for x in ids):
                    r["prep_avail"] = True
                if any(x in PREP or x in TOP for x in cids):
                    r["prep_taken"] = True
                if any(x in REC for x in ids):
                    r["rec_avail"] = True
            prev_prep = False
            for k in sorted(turns):
                r = turns[k]
                if r["slow"]:
                    bucket = "t1_2" if k <= 2 else "t3p"
                    rows["all"][f"turns_{bucket}"] += 1
                    rows[bucket][f"turns"] += 1
                    if r["done"]:
                        rows["all"]["success"] += 1
                        rows[bucket]["success"] += 1
                    else:
                        rows["all"]["fail"] += 1
                        rows[bucket]["fail"] += 1
                        if r["avail"]:
                            cat = "legal_not_taken"
                        elif (not r["top"]) and prev_prep:
                            cat = "prep_missed_prev"
                        elif not r["top"]:
                            cat = "no_top_no_prep"
                        elif r["energy0"] == 0:
                            cat = "energy_empty"
                        else:
                            cat = "resource_or_planning"
                        rows["all"][cat] += 1
                        rows[bucket][cat] += 1
                prev_prep = r["prep_avail"]
        except Exception as e:
            print("ERR", f, repr(e))
    return rows


if __name__ == "__main__":
    files = sorted(glob.glob(sys.argv[1] + "/*.json"))
    rows = run(files)
    for layer in ("all", "t1_2", "t3p"):
        c = rows[layer]
        n = c["turns"]
        print("=====", layer, "turns", n, "fail", c["fail"])
        for k in ("success", "legal_not_taken", "prep_missed_prev", "no_top_no_prep", "energy_empty", "resource_or_planning"):
            print(k, c[k], f"{c[k]/max(c['fail'] if k != 'success' else n,1)*100:.1f}%")
