#!/usr/bin/env bash
set -euo pipefail
cd /home/zhang/code/kaggle/the-pokemon-company
rm -rf build/agents/pLabel
cp -a build/agents/cand26c6M build/agents/pLabel
cp -L build/agents/pLabel/main.py build/agents/pLabel/base_main.py
rm -f build/agents/pLabel/main.py
cp dev/probe_search_label_official.py build/agents/pLabel/main.py
PYTHONPATH=build/port_plain:. ./tools/py -c 'import sys; sys.path.insert(0,"build/agents/pLabel"); import main; print("label probe import ok")'
FORCE=1 bash tools/make_sub.sh pLabel 2>&1 | tail -3
