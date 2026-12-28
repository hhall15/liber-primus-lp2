# Liber Primus LP2: research workbench (hhall15)

Independent, AI-assisted work on the 56 unsolved pages of Cicada 3301's *Liber Primus*, done with Claude Code. Every positive claim has a planted control; negative results are kept as bounds.

**No solution.** What's here:
- **[Round 56 / C32](round56/)** for Dukotah's armada ([issue #86](https://github.com/Dukotah/cicada3301/issues/86)): is the doublet-gap anomaly T7 a mechanism or chance? Also `t7_prediction_check.py`, which any candidate key must pass.
- **OpenPuff v4.00 sweep** ([openpuff_auto/](openpuff_auto/)): GUI automation driving the 2012 build, with a planted control. It covers the levels, chains and passwords that FlareZ123's #1049 didn't.
- **Skip-aware generator sweeps** ([tools/](tools/)), full state, every section. These generators appear in no other public ledger: Delphi `Random`, Python 2.7 `int(random()*29)`, Borland C `rand`, V8 `Math.random` (2012-14 and 2014-15), Go `math/rand` and VB6 `Rnd`.
- **[LOG.md](LOG.md)**: the full round-by-round lab log. **[research/RESEARCH_NOTES.md](research/RESEARCH_NOTES.md)**: who has covered what across the public labs.

The scripts expect the iddqd transcription and page images locally (paths in `tools/lp.py`).
