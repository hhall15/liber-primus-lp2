#!/bin/bash
# Skip-aware overnight queue, in priority order. Each job uses all 12 cores.
cd /c/path/to/cicada/tools
Q=../data/queue
run() { echo "=== $(date) START $1" >> $Q/_progress_skip.txt
        GEN=$2 STARTS=$3 LO=$4 HI=$5 py gen_sweep_skip.py > $Q/$1.log 2>&1
        echo "=== $(date) END $1 :: $(grep -A1 '^TOP' $Q/$1.log | tail -1)" >> $Q/_progress_skip.txt; }
# 1) every LP2 page start, small seeds (page numbers, counters, dates, small ints)
for g in numpy go java dotnet py3 delphi borland vb6; do run skip_${g}_pages_2e24 $g pages 0 16777216; done
# 2) section starts, full seed spaces
run skip_go_sections     go     sections 1 2147483647
run skip_numpy_sections  numpy  sections 0 4294967296
run skip_java_sections   java   sections 0 4294967296
run skip_dotnet_sections dotnet sections 0 2147483648
run skip_py3_sections    py3    sections 0 4294967296
run skip_delphi_sections delphi sections 0 4294967296
run skip_borland_sections borland sections 0 4294967296
echo "=== $(date) SKIP QUEUE DONE" >> $Q/_progress_skip.txt
