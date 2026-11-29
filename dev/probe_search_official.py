"""Official-runner probe: one Search API call, then normal live action.

This is intentionally minimal. It verifies whether SearchBegin/Step/End
can coexist with the live battle in the official runner. The agent does
NOT depend on the search result; it always returns the base action.
"""
import os
import sys

_here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
if _here not in sys.path:
    sys.path.insert(0, _here)
import base_main  # noqa: E402
from ptcg.rl.search_agent import search_begin_raw, search_end, search_step_raw  # noqa: E402

S = {"done": False, "ok": 0, "err": 0}


def agent(obs):
    if obs.get("select") is None:
        S["done"] = False
        return base_main.agent(obs)
    if (not S["done"]) and obs.get("search_begin_input"):
        S["done"] = True
        try:
            det, _ = base_main.SA._determinize(obs)
            root = search_begin_raw(obs, *det)
            search_step_raw(root["searchId"], [0])
            search_end()
            S["ok"] += 1
            print("PROBE_SEARCH_OK", flush=True)
        except Exception as e:
            S["err"] += 1
            print("PROBE_SEARCH_ERR", repr(e), flush=True)
    return base_main.agent(obs)
