#!/usr/bin/env bash
set -euo pipefail
cd /home/zhang/code/kaggle/the-pokemon-company
./tools/py dev/patch_teacher_v4.py
rm -rf build/agents/teacherSlowkingLoop
cp -a build/agents/cand26c6M build/agents/teacherSlowkingLoop
cp -L build/agents/teacherSlowkingLoop/main.py build/agents/teacherSlowkingLoop/base_main.py
rm -f build/agents/teacherSlowkingLoop/main.py
cp dev/teacher_slowking_loop_v4.py build/agents/teacherSlowkingLoop/main.py
PYTHONPATH=build/port_plain:. ./tools/py -c 'import sys; sys.path.insert(0,"build/agents/teacherSlowkingLoop"); import main; print("v4 ok")'
