"""Official-runner Search label probe.

At the first Slowking-online, no-attack, single-pick decision:
  - run a depth-2 legal search for a reachable state with a damaging attack;
  - encode the result in a legal action index so the replay can be decoded
    without needing stdout:
        [0] = path found
        [1] = no path
        [2] = search unavailable
Only one decision per game is overridden.
"""
import os
import sys

_here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
if _here not in sys.path:
    sys.path.insert(0, _here)
import base_main  # noqa: E402
from ptcg.rl.search_agent import search_begin_raw, search_end, search_step_raw  # noqa: E402

SLOWKING = 163
ATTACK = 13
S = {"done": False}


def _slow(obs):
    cur = obs.get("current") or {}
    seat = int(cur.get("yourIndex", 0))
    p = (cur.get("players") or [{}, {}])[seat]
    return any(pk and pk.get("id") == SLOWKING for pk in (p.get("active") or []) + (p.get("bench") or []))


def _has_attack(obs):
    for o in ((obs.get("select") or {}).get("option") or []):
        if int(o.get("type", -1)) == ATTACK:
            return True
    return False


def _path(obs, depth=2):
    if not obs.get("search_begin_input"):
        return None
    det, _ = base_main.SA._determinize(obs)
    root = search_begin_raw(obs, *det)
    try:
        stack = [(root["searchId"], obs.get("select") or {}, 0)]
        while stack:
            sid, sel, d = stack.pop()
            if d >= depth:
                continue
            for i in range(len(sel.get("option") or [])):
                try:
                    st = search_step_raw(sid, [i])
                except RuntimeError:
                    continue
                nobs = st.get("observation") or {}
                if _has_attack(nobs):
                    return True
                nsel = nobs.get("select") or {}
                if nsel and int(nobs.get("current", {}).get("turn", 0)) == int(obs["current"]["turn"]):
                    stack.append((st["searchId"], nsel, d + 1))
        return False
    finally:
        search_end()


def agent(obs):
    if obs.get("select") is None:
        S["done"] = False
        return base_main.agent(obs)
    try:
        sel = obs.get("select") or {}
        if (not S["done"]) and sel.get("type") in (0, "0") and _slow(obs) and not _has_attack(obs):
            opts = sel.get("option") or []
            if len(opts) >= 3 and int(sel.get("minCount", 0)) == 1 and int(sel.get("maxCount", 0)) == 1:
                S["done"] = True
                st = _path(obs, depth=2)
                print("SEARCH_LABEL", st, flush=True)
                return [0] if st is True else ([2] if st is None else [1])
    except Exception as e:
        print("SEARCH_LABEL_ERR", repr(e), flush=True)
    return base_main.agent(obs)
