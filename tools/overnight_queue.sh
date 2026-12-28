#!/bin/bash
# Overnight PRNG queue. Each line: name GEN STARTS LO HI
cd /c/path/to/cicada/tools
Q=../data/queue
run() { echo "=== $(date) START $1" >> $Q/_progress.txt
        GEN=$2 STARTS=$3 LO=$4 HI=$5 py gen_sweep.py > $Q/$1.log 2>&1
        echo "=== $(date) END $1 :: $(grep -A1 '^TOP' $Q/$1.log | tail -1)" >> $Q/_progress.txt; }
run go_sections        go     sections 1 2147483647
for g in java dotnet py3 numpy go; do run ${g}_pages_2e24 $g pages 0 16777216; done
for g in numpy go java dotnet py3; do run ${g}_pages_2e28 $g pages 16777216 268435456; done
run go_pages_full      go     pages 268435456 2147483647
run numpy_pages_full   numpy  pages 268435456 4294967296
run py3_pages_full     py3    pages 268435456 4294967296
echo "=== $(date) QUEUE DONE" >> $Q/_progress.txt
