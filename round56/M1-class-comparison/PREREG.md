# Round 56 / C32, lane M1: PRE-REGISTRATION (confirmatory run)

Claimant: @hhall15. Written 2026-12-28, before the confirmatory run. The exploratory pilot (PILOT_RESULTS.md) has already seen the real stream; that's disclosed in the claim.

## Fixed in advance
- **Code:** `r56_t7_classes.py`, as in this folder (sha256 listed below). Classes C0, S2, PR and TR, with exactly the pilot's prior grids:
  - rate: log-uniform 0.002-0.02 (24 points)
  - switch: 1e-4 to 1e-2 (16 points)
  - PR quiet fraction: {0, 0.1, 0.25}
  - drift: ±1.5 (25 points)
- **Data:**
  - (a) our transcription (12,947 runes, 86 doublets)
  - (b) the repo's canonical unsolved stream from `liber-primus/`, if it differs; both are reported
- **Score:** s = max over {S2, PR, TR} of the log marginal minus C0's log marginal.
- **Plants:** fresh seed **20261229**, **500 per class** (C0, S2, PR, TR). Each is admitted only with 70-110 doublets and T7 in [0.380, 0.46] (C5b's band).

## Decision rules (stated before the run)
1. **Machinery check:** for each mechanism class, the fraction of its plants with s ≥ 3 must be ≥ 0.80. If any class fails, report "underpowered for that class" and draw no conclusion about it.
2. **Attribution:**
   - If the real s ≥ 3, the best class is the candidate T7 model of record.
   - If the real s < 3, file "T7 not attributable at n = 86 to any of these ≤3-parameter classes" (the round's Q5 negative).
3. **Chance vs mechanism (reported, not a gate):**
   - Report P(s ≤ s_real | class) for each class, with add-one smoothing.
   - Report the likelihood ratio chance : best mechanism.
   - A mechanism class is called "rejected" if P < 0.01.

## Not claimed
- Panel-R51-14 plaintext registers. The doublet indicator is plaintext-free, so they don't apply.
- Word-start-tied resets. PR is positional only; this is listed as the red-team target.
- **Command:** `py r56_t7_classes.py plants_t7 500 20261229`
