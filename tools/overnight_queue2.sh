#!/bin/bash
cd /c/path/to/cicada/tools
Q=../data/queue
run() { echo "=== $(date) START $1" >> $Q/_progress2.txt
        GEN=$2 STARTS=$3 LO=$4 HI=$5 py gen_sweep2.py > $Q/$1.log 2>&1
        echo "=== $(date) END $1 :: $(grep -A1 '^TOP' $Q/$1.log | tail -1)" >> $Q/_progress2.txt; }
echo "=== vb6_pages_full done earlier: no key (see vb6 run in session)" >> $Q/_progress2.txt
for g in v8old v8new delphi borland; do run ${g}_sections $g sections 1 4294967296; done
run v8old_pages v8old pages 1 4294967296
run v8new_pages v8new pages 1 4294967296
echo "=== $(date) QUEUE2 DONE" >> $Q/_progress2.txt
