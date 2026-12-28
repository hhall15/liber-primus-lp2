#!/bin/bash
# Waits for the phase-1 sweep to finish, then runs phase 2 (inherits Idle priority from the launcher).
cd /c/path/to/cicada/openpuff_auto
while powershell -NoProfile -Command "if (Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object { \$_.CommandLine -match 'sweep\.py' }) { exit 0 } else { exit 1 }"; do sleep 120; done
PHASE=2 py -u sweep.py 0 1 >> ../openpuff_hits/worker_phase2.log 2>&1
# gap-fill: redo any phase-1 job that did not finish cleanly
py -u sweep.py 0 1 >> ../openpuff_hits/worker0.log 2>&1
