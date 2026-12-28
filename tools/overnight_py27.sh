#!/bin/bash
# Python 2.7 random.seed(int)+randint(0,28) - skip-aware. Dukotah parked their Py2.7 grind at 0.5% of 2^32 (R25).
cd /c/path/to/cicada/tools
Q=../data/queue
run() { echo "=== $(date) START $1" >> $Q/_progress_skip.txt
        GEN=$2 STARTS=$3 LO=$4 HI=$5 py gen_sweep_skip.py > $Q/$1.log 2>&1
        echo "=== $(date) END $1 :: $(grep -A1 '^TOP' $Q/$1.log | tail -1)" >> $Q/_progress_skip.txt; }
run skip_py27_pages_2e24 py27 pages 0 16777216
run skip_py27_sections   py27 sections 0 4294967296
echo "=== $(date) PY27 QUEUE DONE" >> $Q/_progress_skip.txt
