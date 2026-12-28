#!/bin/bash
cd /c/path/to/cicada/openpuff_auto
PHASE=2 py -u sweep.py 0 1 >> ../openpuff_hits/worker_phase2.log 2>&1
