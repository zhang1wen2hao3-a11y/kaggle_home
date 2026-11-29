"""Slowking Rule Teacher v4: only top-known -> attack over search/draw.

Changes vs v0:
  - do NOT force a setter over an attack;
  - do NOT force recovery over an attach;
  - only redirect search/draw -> attack when top is known and attack is legal;
  - keep the Slowking evolution guard.
"""
import os
import sys

_here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
if _here not in sys.path:
    sys.path.insert(0, _here)
import base_main  # noqa: E402

sys.path.insert(0, os.path.join(_here, "..", "..", "port_plain"))
from cg.api import all_attack  # noqa: E402
from ptcg.tracker import InfoTracker  # noqa: E402

TOPSETTER = {1188, 1248}
PREP = {1121, 1152, 1227, 1194}
SLOWKING = 163
ATTACK_DMG = {a.attackId: float(a.damage or 0) for a in all_attack()}
OT_PLAY, OT_ATTACH, OT_EVOLVE, OT_ABILITY, OT_RETREAT, OT_ATTACK, OT_END = 7, 8, 9, 10, 12, 13, 14

_deck = [int(x) for x in open(os.path.join(_here, "deck.csv")) if x.strip()]
_tr = None


def _cid(o, obs, seat):
    for k in ("cardId", "card_id", "id"):
        if o.get(k) is not None:
            return int(o[k])
    if int(o.get("type", -1)) not in (OT_PLAY, OT_EVOLVE, OT_ABILITY):
        return None
    try:
        p = (obs.get("current") or {}).get("players")[seat]
        return int((p.get("hand") or [])[int(o["index"])]["id"])
    except Exception:
        return None


def _online(obs, seat):
    p = ((obs.get("current") or {}).get("players") or [{}, {}])[seat]
    return any(pk and pk.get("id") == SLOWKING for pk in (p.get("active") or []) + (p.get("bench") or []))


def agent(obs):
    global _tr
    base = base_main.agent(obs)
    try:
        if obs.get("select") is None:
            _tr = None
            return base
        sel = obs.get("select") or {}
        if sel.get("type") not in (0, "0"):
            return base
        seat = int((obs.get("current") or {}).get("yourIndex", 0))
        if _tr is None:
            _tr = InfoTracker(_deck)
        _tr.update(obs)
        opts = sel.get("option") or []
        if not opts:
            return base
        base0 = int(base[0]) if base else -1
        if base0 < 0 or base0 >= len(opts):
            return base
        attacks = [i for i in range(len(opts)) if int(opts[i].get("type", -1)) == OT_ATTACK
                   and ATTACK_DMG.get(int(opts[i].get("attackId") or 0), 0) > 0]
        preps = [i for i in range(len(opts)) if _cid(opts[i], obs, seat) in PREP]
        setters = [i for i in range(len(opts)) if _cid(opts[i], obs, seat) in TOPSETTER]
        evos = [i for i in range(len(opts)) if int(opts[i].get("type", -1)) == OT_EVOLVE
                and _cid(opts[i], obs, seat) == SLOWKING]

        # Only stop search/draw when top is known and an attack is already legal.
        if bool(_tr.top_ids) and attacks and (base0 in preps or base0 in setters):
            return [attacks[0]]

        return base
    except Exception:
        return base
