"""Live attack-cycle feasibility probe.

Given a live obs with `search_begin_input`, enumerate legal root actions and
short sequences, return whether any reachable state has a legal damaging
attack. This is a diagnostic tool, not a policy.

Requires a SearchAgent instance for determinization/guess handling.
"""
from __future__ import annotations

from ptcg.rl.search_agent import search_begin_raw, search_end, search_step_raw

ATTACK = 13


def _has_attack(obs):
    sel = obs.get("select") or {}
    for o in sel.get("option") or []:
        if int(o.get("type", -1)) == ATTACK:
            return True
    return False


def _legal_actions(sel):
    n = len(sel.get("option") or [])
    lo = int(sel.get("minCount") or 0)
    hi = min(int(sel.get("maxCount") or 0), n)
    if lo == 1 and hi == 1:
        return [[i] for i in range(n)]
    return [[i] for i in range(n)]  # probe only single-pick paths


def attack_path(agent, obs, max_depth=3):
    """Return (status, path, states).

    status: True = path found, False = exhausted, None = search unavailable.
    """
    if _has_attack(obs):
        return True, [], 1
    if not obs.get("search_begin_input"):
        return None, [], 0
    det, _ = agent._determinize(obs)
    try:
        root = search_begin_raw(obs, *det)
    except Exception:
        return None, [], 0
    try:
        stack = [(root["searchId"], obs.get("select") or {}, 0, [])]
        seen = 0
        while stack:
            sid, sel, depth, path = stack.pop()
            if depth >= max_depth:
                continue
            for acts in _legal_actions(sel):
                seen += 1
                try:
                    st = search_step_raw(sid, acts)
                except RuntimeError:
                    continue
                nobs = st.get("observation") or {}
                if _has_attack(nobs):
                    return True, path + [acts], seen
                nsel = nobs.get("select") or {}
                if not nsel or int(nobs.get("current", {}).get("turn", 0)) != int(obs["current"]["turn"]):
                    continue
                stack.append((st["searchId"], nsel, depth + 1, path + [acts]))
        return False, [], seen
    finally:
        search_end()
