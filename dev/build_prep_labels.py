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


def one(f, out):
    d = json.load(open(f, encoding="utf-8"))
    ds = decks_any(d.get("steps") or [])
    mine = [i for i, v in ds.items() if len(v) == 60 and h8(v) == MY]
    if not mine:
        return 0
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
        r = turns.setdefault(my_turn, {"decisions": [], "attack": False})
        opts = (obs.get("select") or {}).get("option") or []
        chosen = [opts[i] for i in act if 0 <= i < len(opts)]
        ids = [cid(o, obs, me) for o in opts]
        cids = [cid(o, obs, me) for o in chosen]
        avail = any(int(o.get("type", -1)) == 13 and DMG.get(int(o.get("attackId") or 0), 0) > 0 for o in opts)
        done = any(int(o.get("type", -1)) == 13 and DMG.get(int(o.get("attackId") or 0), 0) > 0 for o in chosen)
        r["attack"] |= done
        if not slow(obs, me):
            continue
        p = (obs.get("current") or {}).get("players")[me] or {}
        a = (p.get("active") or [None])[0] or {}
        r["decisions"].append({
            "file": f, "step": t, "seat": me, "turn": my_turn,
            "turn_bucket": int(my_turn <= 2),
            "top_known": int(bool(tr.top_ids)),
            "attack_avail": int(avail),
            "prep_avail": int(any(x in PREP or x in TOP or x in REC for x in ids)),
            "prep_taken": int(any(x in PREP or x in TOP or x in REC for x in cids)),
            "energy": len(a.get("energies") or []),
            "bench": len(p.get("bench") or []),
            "hand": len(p.get("hand") or []),
            "prizes": len(p.get("prize") or []),
            "active_slowking": int(bool(a.get("id") == SLOWKING)),
            "attack_this": 0,
        })
    n = 0
    for k in sorted(turns):
        r = turns[k]
        a1 = turns.get(k + 1, {}).get("attack", False)
        a2 = a1 or turns.get(k + 2, {}).get("attack", False)
        a3 = a2 or turns.get(k + 3, {}).get("attack", False)
        for rec in r["decisions"]:
            rec["attack_this"] = int(r["attack"])
            rec["attack_1"] = int(a1)
            rec["attack_2"] = int(a2)
            rec["attack_3"] = int(a3)
            out.write(json.dumps(rec, ensure_ascii=False) + "\n")
            n += 1
    return n


if __name__ == "__main__":
    files = sorted(glob.glob("epsoide_26c6_all/*.json"))
    with open("data/26c6_prep_labels_human.jsonl", "w", encoding="utf-8") as out:
        total = sum(one(f, out) for f in files)
    print("frames", total)
