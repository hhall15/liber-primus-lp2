# Round 60 T1 shard (book pp. 14-18): results so far

## Blind vision reads (Claude), hashes posted on #90 before scoring

| page | canon runes | agreement |
|---|---|---|
| 14 | 137 | 94.2% |
| 15 | 159 | 92.5% |

Both clear the PREREG 90% stop rule.

## Confusion table (pp. 14-15)
- canon ᛞ D was read as ᛗ M in **7/8**. Canon M was read correctly 5/5.
- canon ᚦ TH was read as ᚹ W in **7/13**. Canon W was read correctly 4/4.
- canon ᚫ AE was read as ᚠ F in 2/7.
- All other classes had 0 errors.
- No disagreement suggests a canon error.

**Implication:** vision-model M reads at canon-D positions are biased evidence. That's consistent with #40's pixel resolution of gpos 9877.

## Hybrid reader (validation)
- **Method:** vision assigns the family (D/M/E, TH/W, F/O/A/AE). Within a family, binary-mask IoU decides, comparing against the top-5 mean of templates from **other** LP2 pages (iddqd 40-72, excluding book pp. 13-18): 39-44 templates per class.
- **p14:** 26/26 confusable glyphs correct.
- **Caveats:** the templates are labelled by the canon of other pages, so within-family calls are not lineage-independent. The R1 red team should count them separately from the pure vision reads.
