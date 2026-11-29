#!/usr/bin/env bash
set -euo pipefail
cd /home/zhang/code/kaggle/the-pokemon-company
rm -rf build/agents/probeSearchOfficial
cp -a build/agents/cand26c6M build/agents/probeSearchOfficial
cp -L build/agents/probeSearchOfficial/main.py build/agents/probeSearchOfficial/base_main.py
rm -f build/agents/probeSearchOfficial/main.py
cp dev/probe_search_official.py build/agents/probeSearchOfficial/main.py
PYTHONPATH=build/port_plain:. ./tools/py -c 'import sys; sys.path.insert(0,"build/agents/probeSearchOfficial"); import main; print("probe agent import ok")'
