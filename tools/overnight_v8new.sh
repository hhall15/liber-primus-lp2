#!/bin/bash
# Parallel slot freed by py27: V8 2014-15 (v8new). overnight_unique.sh must be stopped before it reaches v8new.
cd /c/path/to/cicada/tools
Q=../data/queue
run() { echo "=== $(date) START $1" >> $Q/_progress_skip.txt
        GEN=$2 STARTS=$3 LO=$4 HI=$5 py gen_sweep_skip.py > $Q/$1.log 2>&1
        echo "=== $(date) END $1 :: $(grep -A1 '^TOP' $Q/$1.log | tail -1)" >> $Q/_progress_skip.txt; }
run skip_v8new_sections v8new sections 0 4294967296
run skip_v8new_pages_2e24 v8new pages 0 16777216
echo "=== $(date) V8NEW QUEUE DONE" >> $Q/_progress_skip.txt
