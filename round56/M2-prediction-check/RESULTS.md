# Round 56 / C32, lane M2: t7_prediction_check.py

A candidate LP2 key must reproduce the ciphertext. It must also imply an anti-repeat filter that **leaks at one constant rate in [0.10, 0.30]** (the ledger's q ≈ 0.81), evenly across the eight sections and across 1600-rune blocks. That's rule R1, from the M1 pilot, where C0 is the class of record. The post-hoc partial-reset window (runes 2739-4379) is reported as R2 for information only.

Calibration:
- **Self-test, planted keys, seed 3301:**
  - q = 0.81 everywhere: PASS.
  - q = 0.40: FAIL (rate).
  - q = 0.81, switched off after rune 8000: FAIL (homogeneity p = 0).
- **False FAIL on true keys:** 2/100 (two homogeneity tests at α = 0.01). Seed 7, `calib.py`.

Usage: `py t7_prediction_check.py candidate.tsv [--op add|sub]`. One row per unsolved rune: plain, key, skipped.
