# Research notes, 2026-12-28 (what the other labs have covered)

Sources: Dukotah/cicada3301 (ELIMINATION-LEDGER.md, PICKUP-HERE.md; 51 rounds, updated 2026-12-28), FlareZ123/liber-primus (issues #39, #1049, #1064; ~3,000 issues), RiskAverseTech/cicada-ioc (STATUS.md; 82 sections, paused 2026-11-01).

## Already covered by others (don't redo)
- Skip-aware running keys, 122 texts (Dukotah C18, 2026-07), and every library text at every offset (R49). Our round 7 duplicates this.
- Transposition-proof ("order-free") number streams and keywords (Dukotah R49-T1, 2026-12-11). Our round 9 duplicates this, so I stopped it.
- PRNGs: PHP mt_rand over all 2^32 seeds, bash, hashed phrases, KDFs over 534 secrets, 8 more PRNGs up to 2^18 seeds (RAT §31).
- Cicada's own binary pads (2013 `_560.*`, 761.mp3, twitter.txt), the Bitcoin chain, NIST Beacon, RANDOM.ORG: Dukotah PA-3, negative.
- Shared keystream between pages: negative (Dukotah R49-D1).
- OpenPuff v4.00 (FlareZ123):
  - all 58 single pages at Medium
  - 58-page chain at Medium and Maximum
  - 7-page cuneiform chains with A=33011033 and A=10333301 at Medium and Maximum
  - native 7-JPEG planted positive
- 33011103 comes from a 2024 retrospective typo; the real 2014 password is 33011033 (#1064).

## Our genuinely new lane (running)
- Single pages 17-72 at the **six non-Medium levels**, A=33011033.
- The 58-page published-order chain (17-74) at **High, Very High, Low, Very Low and Minimum**.
- Phase 2: 21 more passwords at Maximum and Medium.
- Skip-aware full-2^32 seed sweeps for .NET, Python 3, Delphi and Borland. Dukotah lists full 2^32 coverage per generator as open.

## Where the field's frontier is
- RiskAverseTech found structure: the cipher "knew where the words were".
  - echoes inside words at fixed gaps (lag 5: equal runes; lag 6: affine 24−2c)
  - one filler rune in about half the words
  - That points to a word-aware construction, not a plain stream cipher.
- Dukotah: everything concretely constructible has been falsified. What would reopen the case is outside evidence: a new signed Cicada release, the AN END hash page, or the private pad.

## Random-number generators: who covered what (checked 2026-12-28)
- **pnotisdev (GPU, Oct 2026):** PHP, glibc, .NET, py3, mt32, mt31, Java, MSVC, drand48, Ruby over all 2^32 seeds at every section, skip-aware; epoch-second seeds 2011-15; millisecond timestamps 2012-14; seeds below 2^27 on 44 page windows.
- **Dukotah:** PHP mt_rand, bash, ISAAC, BBS, LFSR, Geffe (small seed sets); Py2.7-MT 2^32 grind parked at 0.5%; direct-output tests for drand48, glibc, CPython 2.7, MSVC and ANSI LCG.
- **RiskAverseTech:** xorshift, PCG32, MINSTD, RANDU, SplitMix64 (up to 2^18 seeds).
- **Only here:**
  - Go math/rand, full 2^31 (done, null).
  - VB6 Rnd, full 2^24 (done, null).
  - Delphi (done, null); Borland C (22695477) and V8 Math.random 2012-14 / 2014-15 (full 2^32 state, running).
  - Python 2.7 int(random()*29) (running; may overlap pnotisdev's second key map).

## OpenPuff structural check
v4.00 keeps APP0, the ICC profile and both quantization tables byte-identical, and changes only the entropy-coded data. The page headers can't show whether OpenPuff was used, so unlike OutGuess it can't be excluded structurally.

## Honest bottom line
- Five public labs ran billions of planted-control decodes in 2026, and none has a breakthrough.
- Cicada's last verified message is from April 2017.
- Our remaining distinctive contributions:
  1. the OpenPuff level/chain coverage
  2. the four or five generators nobody lists
- What would really reopen the case is outside evidence: a new 7A35090F-signed message, the AN END hash page, or the private key material.

## Research loop, 2026-12-28 late night: leads checked, all already covered
- **DJU BEI repeat:** the only repeated 6-gram; the second copy is the book's last 6 runes. Ours: drift-tolerant two-time-pad test, inconclusive (8% power). pnotisdev row `djubei-reuse`.
- **Faint marks in the page images:** pnotisdev `page-scan-audit`, full resolution, planted controls, none found.
- **The 2014 onion index page** (IA item ky2khlqdf7qdznac.onion): title "133", div id "331", images 0-57.jpg, no comments. Dukotah logged it and SHA-512'd it against AN END.
- **pnotisdev open rows** (outer alphabet, unkeyed insertions, layer-2 slices, H1/H2, OEIS short sequences, new key sources) all need their word-aware R4 decoders, not our tooling. Liber AL, the rune poem and RAND's Million Digits were already run by Dukotah (C18, PA-3).
- **Lag-5 "S" echoes:** RiskAverseTech's 11 sites include S-D-NG-G-L-S-D-NG, where "SDNG" repeats inside one word. That points to a per-word key fragment repeating at lag 5 (RAT §46 tested period-5 per-word keys: fits the equality count, fails the rest).
- **Verdict:** in our toolset, the only lanes nobody covers are the OpenPuff coverage and the Delphi, Borland, V8 and Py2.7 generators. All are running.

## New labs this week (checked 2026-12-28 afternoon)
- **y22t19053/cicada3301-lp2-exclusions (C12, GPU):** full 2^32 seeds of mt19937, php_mt, cpython3, lua/awk, TeX Lehmer (2^31-1) and pdfTeX (2^28), matching the first 64 draws exactly (no skip model). Not covered: drand48 and java.util.Random 48-bit full state.
- **Dukotah ARMADA-ROADMAP (2026-12-27):** rounds 52-61 pre-aimed for volunteers. Open now: 52 (M3L-vs-coin statistic), 54 (unshuffle statistic), 56 (T7 model comparison); 53 G1/G2, 59 P2/P3, 60 T2/T3.
- **Also new:** Wrinck, deynesdev, zoran-kirsic-IR, Hemiize, lskarada (a 42M evals/s C++ engine), open-liber-primus (coordination site), and 2retooz270703 (claims a "breakthrough"; unverified).
- **Delphi, Borland, V8 and Py2.7:** still in no other ledger.

## T7 (the doublet-clustering anomaly): independent reproduction, 2026-12-28
- **Reproduced from our own transcription (12,947 runes, 86 doublets):** T7 = 0.379, versus Dukotah's 0.380. Under uniformly placed doublets it averages −0.012 ± 0.104, so p ≈ 0.0005 (20,000 draws).
- **Driver:** a run of long gaps with doublets at 2739, 3139, 3842 and 4379 (gaps 400, 703, 537). This matches Round 51's "partial-reset lead, runes 2750-4375".
- **Doublet rate by section (post hoc, NOT significant once you allow for the choice of split):** sections 7-11 run 5.2-5.5 per 1000, sections 12-14 run 7.6-10.8, section 15 runs 6.3. The first four sections have 29 of 86 doublets where 36.5 are expected (binomial p ≈ 0.05 one-sided, before correcting for the choice of split).
- **Relevant open work:** Dukotah Round 56 (T7 model comparison; prediction checker for candidate keys) is claimable now. Doing it properly needs their panel-R51-14 and C5b machinery. That's a multi-session job, and claiming it means posting on GitHub.

## Red dot-grid marks: no hidden channel (2026-12-28)
`research/reddots.py` finds every small red mark on pages 0-74 and compares the exact dot geometry, with a 3 px tolerance.
- LP2 has only two shapes:
  - T6, 13 dots, 14 copies, on pages 17, 19, 20, 23, 31, 39, 43, 49, 50×2, 56×2, 72 and 73.
  - T7, 10 dots, on pages 53, 55, 66 and 73.
- Every copy is pixel-identical, so the marks are ornaments, not data. A naive grid quantisation flagged page 43 as different; that was an artifact.
- LP1 uses other shapes: T0 eleven times, plus one-offs on pages 3, 4, 11 and 12.
- The colour is the same red everywhere (RGB ≈ 171, 9, 10).
- **Production clue:** pages 21, 22, 26-30, 51 and 52 are RGB files with zero chroma. The grayscale-encoded pages come in runs (33-38, 41-42, 45-48, 58-65, 67-69). This fits batch export settings, not a message.

## Rune-shape channel and automated canon audit (2026-12-28)
- **The pages are pure bilevel.** There are zero mid-grey pixels on gray pages and 0.2% on RGB pages, so there's no anti-aliasing.
- **Same-class copies match to within 1 px.** About 40-50% of the copies of Y, M, E, U, O, L, R, N and B form a second version, which differs from the first by every stroke edge shifting exactly 1 px (`research/glyph_vshow.py`, `glyph_variant_diff.png`). That is the bilevel rasteriser rounding a fractional glyph position, not a designed mark.
  - Classes whose stroke edges sit on whole pixels (I, C, H, J, P) show no variants.
  - The variant mixes within every page, at 7-21%.
  - **No shape channel.**
- **Intra-word spacing is regular.** 98% of ink-to-ink gaps are within ±2 px of an additive per-class advance model (`glyph_layout.py`). The outliers are mis-segmented boxes. **No spacing channel.** A per-line justification term adds nothing.
- **Automated canon audit (`canon_audit2.py`):** 2,947 glyphs from 16 LP2 images (iddqd 26-66) were leader-clustered by padded XOR shape, with a threshold of 300 px, into 41 clusters. All 29 classes are represented.
  - 128 of 131 lines pair with the canon. The 3 mis-paired lines are segmentation errors: img 28 L12, and img 56 L4 and L5.
  - There are **0 isolated canon disagreements** inside the 128 good lines. About 2,900 runes (≈22% of LP2) are pixel-consistent with the canon.
  - This is independent of any reader. It strengthens Round 60's "no canon error" result.
  - A first nearest-neighbour version reported 386 "disagreements". Those were tie-break artifacts at distance 0 (`canon_audit.py`, superseded).
- **Coverage limit:** pages locked by the OpenPuff sweep, and pages whose line count did not match, were skipped. Extending coverage to every LP2 page is a cheap follow-up.
