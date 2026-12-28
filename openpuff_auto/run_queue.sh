#!/bin/bash
# OpenPuff queue: phase 1 (new-vs-FlareZ123 combos first), phase 2 (21 passwords), then gap-fill phase 1.
cd /c/path/to/cicada/openpuff_auto
py -u sweep.py 0 1 >> ../openpuff_hits/worker0.log 2>&1
PHASE=2 py -u sweep.py 0 1 >> ../openpuff_hits/worker_phase2.log 2>&1
py -u sweep.py 0 1 >> ../openpuff_hits/worker0.log 2>&1
