# Round 56 / C32, lane M1: EXPLORATORY pilot (run before pre-registration, disclosed in the claim)

Data: our transcription of LP2's unsolved stream (12,947 runes) gives 86 doublets and T7 = 0.379 (ledger value 0.380).
Model: 0/1 doublet indicator over 12,946 slots; exact forward-algorithm likelihood; marginal likelihood over fixed prior grids
(rate log-uniform 0.002-0.02; switch rate 1e-4 to 1e-2; drift ±1.5 in log rate). Code: `r56_t7_classes.py`.

## Real stream
| class | log marginal | vs C0 |
|---|---|---|
| C0 constant rate | −519.12 | 0 |
| S2 two-state sessions | −519.18 | −0.05 |
| PR partial reset (quiet state) | −519.52 | −0.40 |
| TR drift / fatigue | −520.20 | −1.08 |

## Plants matched to LP2 (70-110 doublets, T7 in [0.380, 0.46]; 100 per class; seed 5656)
| generating class | mechanism beats C0 by ≥ 3 nats | score ≤ real (−0.05) | recovered as itself |
|---|---|---|---|
| S2 | 0.94 | **0/100** | 0.88 |
| PR | 0.93 | **0/100** | 0.41 (0.58 go to S2) |
| TR | 0.86 | **0/100** | 0.85 |
| C0 (chance, T7 matched by luck) | 0.15 | **4/100** | 0.06 |

## Reading
- The detector is powered: when a session, reset or drift mechanism produces LP2-like T7, it beats constant rate by at least 3 nats 86-94% of the time.
- On LP2 it never comes close. No mechanism plant (0/300) is that unstructured; 4% of chance-T7 plants are.
- So **T7 in LP2 is not attributable to any of these ≤3-parameter classes**, and it looks like a chance excursion. Most of it comes from one quiet stretch (doublets at 2739, 3139, 3842 and 4379).
- Doublet spacing is otherwise ordinary: gap CV 0.94 versus 0.98 ± 0.10; the smallest gap is 6 (p ≈ 0.06); median gap 113.
- **Caveats:**
  - Exploratory, not pre-registered.
  - Our transcription, not panel-R51-14.
  - The coarse prior grids are frozen as-is for the confirmatory run.
  - PR and S2 are poorly separated from each other (that doesn't affect the C0 comparison).
  - "Partial reset at word starts" is approximated by a positional quiet state, not tied to the printed word boundaries.
