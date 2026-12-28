#!/bin/bash
# Generators no public ledger lists (checked 2026-12-28 vs pnotisdev registry, Dukotah, RiskAverseTech):
# Delphi Random, Borland C rand (22695477, != MSVC), V8 Math.random 2012-14 and 2014-15. Full 2^32 state, skip-aware.
cd /c/path/to/cicada/tools
Q=../data/queue
run() { echo "=== $(date) START $1" >> $Q/_progress_skip.txt
        GEN=$2 STARTS=$3 LO=$4 HI=$5 py gen_sweep_skip.py > $Q/$1.log 2>&1
        echo "=== $(date) END $1 :: $(grep -A1 '^TOP' $Q/$1.log | tail -1)" >> $Q/_progress_skip.txt; }
run skip_delphi_sections  delphi  sections 0 4294967296
run skip_borland_sections borland sections 0 4294967296
run skip_v8old_sections   v8old   sections 0 4294967296
run skip_v8new_sections   v8new   sections 0 4294967296
run skip_v8old_pages_2e24 v8old   pages 0 16777216
run skip_v8new_pages_2e24 v8new   pages 0 16777216
echo "=== $(date) UNIQUE QUEUE DONE" >> $Q/_progress_skip.txt
