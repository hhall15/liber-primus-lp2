# Liber Primus workbench

Run everything with `py -I tools\<script>.py` from `C:\path\to\cicada`.

| Script | What it does |
|---|---|
| `tools/lp.py` | Core library: Gematria Primus, transcription parser, ciphers (atbash, shift, Vigenère, stream), IoC and trigram scoring |
| `tools/build_lm.py` | Builds the rune-trigram English model from `corpus/` into `data/rune_ngrams.txt` |
| `tools/verify.py` | Decrypts the known-solved sections as a sanity check |
| `tools/stats.py` | IoC, doubled runes and periodic IoC for every section |
| `tools/diffs.py` | Differences between neighboring runes in the unsolved text |
| `tools/doublets.py` | Where the surviving doubled runes occur |
| `tools/attack_streams.py` | Number-sequence keys: primes, totient, Fibonacci, pi, e, phi, sqrt2, squares and more |
| `tools/attack_runkey.py` | Running-key attack using every text in `corpus/`, the LP's solved plaintext and its ciphertext as keys |
| `tools/attack_autokey.py` | Ciphertext autokey (all gaps up to 300) and plaintext autokey (all primers up to 3 runes) |

Data: `data/lp.txt`, the master transcription from github.com/rtkd/iddqd, split into 18 sections by `$`.
Unsolved sections: 7, 8, 9, 11, 12, 13, 14, 15 (12,947 runes). Section 10 is only 9 runes.

## Findings (2026-12-21)
- Unsolved IoC is 1.00, i.e. flat. That rules out monoalphabetic ciphers and any Vigenère with a period of 29 or less.
- Doubled runes occur at **0.19×** the rate random text should give (86 instead of ~446).
  - The difference histogram between neighbors is flat except at 0.
  - The doublets are spread evenly within words, across words and across lines, and no rune is favoured.
  - Solved sections, including the Vigenère and totient-stream ones, do not show this. The unsolved pages use a different method.
- No result came near English. Real English scores about −3.5 and random text about −6.8; the best results were:
  - number-sequence streams, about 82,000 variants: −5.93
  - running keys over about 2 million offsets in 9 texts: −4.73
  - autokey: −4.77

## Ideas still open
- A key from outside the book, such as the 2014 deep-web page or the OutGuess data.
- A key stream built to avoid doubled runes, e.g. the key is re-drawn whenever a doublet would appear.
- Keys that mix the Gematria prime value with the position.
- Transposition before substitution.

## Round 2 (2026-12-21)
Prior art to check before testing anything: github.com/Dukotah/cicada3301 (LEDGER.json, 452 rows) and github.com/Wulfic/Cicada3301-Liber_Primus (constraints C1–C29).

- `tools/hashes512.py`: pure-Python Whirlpool, BLAKE-512 and Skein-512, each checked against its official test vectors.
- `tools/hash_sweep.py`: the page 56 hash tested against all 310 files in the iddqd archive (`archive/`) and 27,203 strings: every text line, every onion address, and phrases.
  - Up to 11 algorithms per input: SHA-512, SHA3-512, BLAKE2b, Keccak-512, SHAKE256, double SHA-512, SHA-512 of the hex digest, Whirlpool, BLAKE-512, Skein-512 and Streebog-512.
  - 1.4 million evaluations: no full match and no 32-bit prefix match.
  - The four slow pure-Python hashes ran only on files under 6 KB.
- `tools/t7.py`: confirms that the surviving doublets cluster: lag-1 gap autocorrelation r=0.379, p=0.0003.
  - Doublets per 1,000 runes range from 2 to 11.
  - So the doublet-avoidance rule was applied with varying reliability, consistent with a human checking by hand.

## Round 3: hidden data in the images (2026-12-21)
- `tools/jpeg_meta.py`: structure of all 75 page images.
  - Only 05.jpg has data appended after the image. That page is a palindrome file: the page, then a byte-reversed copy of itself, then the reversed text of the known LP1 magic square (272 138 341 131 151 …, rows sum to 1033). It's known, so no new key.
  - All 58 LP2 pages carry the same APP2 block, a Ghostscript "Artifex sRGB" color profile, so they were rendered with Ghostscript.
  - LP2 pages come in two encodings: color pages (two quantization tables) and grayscale pages (33–38, 41, 42, 45–48, 58–65, 67–69).
- `tools/outguess_py.py`: pure-Python port of OutGuess 0.2 extraction.
  - Matches the archived outputs byte for byte on 8 of 9 test pages (00, 03, 04, 08, 10, 17, 43, 73).
  - The mismatch is page 33 (grayscale): it gives the 58,152-byte junk blob, while the archive has an empty file.
- The 58,152-byte OutGuess "payloads" from LP2 pages are junk. They all share the same header bytes, which are read from identical blank page margins.
- `tools/og_sweep.py`: tried 172,647 passwords on 64 pages: LP2 pages 17–72 plus LP1 pages 04, 05, 06, 07, 09, 14, 15 and 16.
  - Passwords: LP text, rune words, archive lines, 20,000 words in three capitalizations, and 0–100,000.
  - Result: 0 strong hits.
- **Structural argument:** OutGuess writes a fresh JPEG with libjpeg defaults and copies no extra blocks, so its output never has a color profile. Every LP2 page has one, so LP2 was almost certainly never OutGuess-embedded, with or without a password.
- Open: page 04's 7,524-byte OutGuess payload (LP1) has an entropy of 7.98 bits per byte, i.e. random-looking. It's either encrypted data or junk.

## Round 4 (2026-12-22)
- `tools/qtables.py`: identifies the JPEG quality from each page's compression tables.
  - Pages with real OutGuess messages were saved at IJG quality 75 or 100, which is OutGuess output.
  - Page 04, every other no-message LP1 page, and all LP2 pages were saved at quality 92 (a renderer default).
  - So page 04's 7,524-byte "payload" is junk, and the LP2 pages were never OutGuess-embedded.
- `data/2014_walkthrough.txt`: text of the 2014 walkthrough PDF (embeddedsw.net).
  - It confirms Cicada used **OpenPuff** in 2014: `magicsquares.txt` hidden in the onion 5 MP3 "Interconnectedness". It held three magic squares (3301/1033/1033) that had to be submitted.
  - So OpenPuff on the LP2 images is a lead nobody can sweep: it is closed-source, GUI-only and takes 3 passwords.
- `tools/prng_numba.py`: exhaustive seed sweeps of two generators listed as untested in Dukotah's ledger (B-03/B-21).
  - `java.util.Random` with all 2^32 int seeds, and the .NET Framework `System.Random` with all 2^31 seeds.
  - Keys come from the idiomatic call (`nextInt(29)` / `Next(29)`) and are tried under 6 cipher conventions against the first 24 runes of LP2 (section 7).
  - Hits are verified on 48 runes.
  - Both generators are checked against known outputs (Java: seed 0 gives -1155484576 and seed 42 gives -1170105035; .NET: seed 0 gives 1559595546 and seed 1 gives 534011718).
- Results (keys tried at the start of all 8 LP2 sections, 6 conventions each):
  - `java.util.Random` `nextInt(29)`, all 2^32 int seeds: **no key**. The best candidate reads as gibberish (score −4.18 on 48 runes; English ≈ −3.5).
  - .NET `System.Random` `Next(29)`, all 2^31 seeds: **no key**. Best −4.23, also gibberish.
- `tools/py3_mt_sweep.py`: Python 3 `random.seed(n)` with `randint(0,28)`, `randrange(29)` or `choice(29 runes)` (same stream), all n < 2^32.
  - It matches CPython's own output on 6 test seeds.
  - The ledger lists "library wrappers" as not covered.
  - Result, all 2^32 seeds × 8 sections × 6 conventions: **no key**. Best −4.41 on 48 runes, gibberish.
- Remaining leads that can't be run from here:
  - OpenPuff on the LP2 images: a GUI program needing 3 passwords.
  - The 2014 onion pages, which are offline and were never archived as full dumps.
  - Seeds wider than 32 bits, or time-based seeds.

## Round 5 (2026-12-22)
- `tools/whirlpool_nb.py` + `tools/hash_big.py`: all 250 archive files of 6 KB or more, plus the two hidden pieces from page 05.
  - Hashed with Whirlpool, BLAKE-512, Skein-512 and Streebog-512, and on reversed bytes with all 11 functions: 3,750 hashes.
  - **No match** for the page 56 hash. Together with round 2, every archive file and line of text has now been tried under 11 512-bit functions.
- Java `new Random(System.currentTimeMillis())`, every millisecond from 2013-01-01 to 2014-06-01 (44.6 billion seeds), scored on section 7: **no key**. Best −4.18, gibberish.
- .NET `new Random()` with no seed is seeded from the uptime in milliseconds, which is always below 2^31, so the round 4 .NET sweep already covers it: **no key**.
- `tools/py3_strseed.py`: Python 3 `random.seed(<text>)` (SHA-512-based, unlike Python 2) on 172,578 phrases × 8 sections × 6 conventions: **no key**.
  - It matches CPython on 5 test phrases, including a rune string.
- NumPy legacy `np.random.seed(n)` + `randint(0,29)`: `MODE=numpy tools/py3_mt_sweep.py`, all 2^32 seeds. It matches the real NumPy on 6 seeds.
  - A variable clash invalidated the first run; this is fixed and it's being rerun.
- OpenPuff: FlareZ123 issue #39 ran native OpenPuff v4.00 on all 58 LP2 JPEGs with A=33011033, JPEG "Medium" only, and got "corrupted stream" every time.
  - Still untested: A=33011103, the other JPEG bit-selection levels (including Maximum, which the 2014 MP3 used), and image chains at those levels.
  - LibrePuff (tweqx) only parses WAV, so this can't be automated. See `OPENPUFF_GUIDE.md` for a by-hand procedure.
- NumPy legacy `np.random.seed(n)` + `randint(0,29)`, all 2^32 seeds × 8 sections × 6 conventions (rerun with the fix): **no key**. Best −4.30, gibberish.
- `tools/batch_vs_doublets.py`: is the doublet-survival rate different on grayscale-encoded vs color LP2 pages?
  - Transcription page k = image k+2 for LP2, because two LP1 images contain no runes.
  - Grayscale 0.21× vs color 0.18×, permutation p=0.59: **no link** between rendering batches and doublet "sessions".

## Round 6 (2026-12-22, overnight)
- **New generators**, all checked against known output before any sweep:
  - Go `math/rand` (Go 1.0–1.19, `rand.Seed(n)` + `rand.Intn(29)`): `tools/gen_sweep.py`.
    - It reproduces Go's well-known `Seed(1)` → `Intn(100)` sequence 81 87 47 59 81 18 25 40 56 0.
    - It computes the 607-word state for any seed directly, which makes all 2^31 seeds affordable.
  - Ruby `srand(n)` + `rand(29)`: from Ruby 2.0's `random.c`, for n < 2^32 this is `init_genrand(n)` then `genrand & 31` with retry. **That is exactly NumPy legacy**, so the round 5 NumPy sweep already covers Ruby: no key.
  - `tools/gen_sweep2.py`: generators with small state, swept over every state, which covers every way of seeding them (including clock and unseeded):
    - V8 2012–2014 `Math.random` (Node 0.10, Chrome of the time). Read from Node 0.10's bundled `v8.cc`. Uses the first of its two 16-bit halves only; this agrees with the full generator on 99.96% of key values.
    - The later V8 MWC variant.
    - Delphi `Random(29)`.
    - Borland/MSVC-style `rand()%29`.
    - VB6 `Int(Rnd*29)`.
- Visual Basic 6 `Rnd`, every one of its 2^24 states × every LP2 page start (55) × 6 conventions: **no key**. Best −4.49, gibberish.
- **Skip-aware decoding (the important new piece):** `tools/skipaware.py`, `tools/test_skipaware.py`.
  - The LP2 doublet deficit (0.19×) suggests the encryptor skipped a key value whenever it would produce a doublet.
  - A plain "decrypt and score" sweep then goes off track after the first skip. In a planted test (real Liber Primus English, random key, skip rule applied), rigid scoring found the true key only **55%** of the time.
  - The skip-aware scorer branches at every point where a skip was possible. It found the true key **97%** of the time, and random keys never got close (99.9th percentile −5.14 vs threshold −4.0). The full decoder recovers the planted text 100%.
  - **So every earlier PRNG negative (mine and, as far as I can tell, the public ledgers') was only about half as strong against this model.**
  - `tools/gen_sweep_skip.py` re-runs everything skip-aware. Queue: `tools/overnight_skip.sh`; progress is in `data/queue/_progress_skip.txt`, logs in `data/queue/`.
- **Skip-aware, every LP2 page start (55), seeds 0..2^24 (page numbers, counters, dates, small ints), 6 conventions: no key for any generator.**
  Best scores on 120 runes (true key ≈ −3.5): NumPy/Ruby −5.35, Go −5.40, Java −5.44, .NET −5.39, Python 3 −5.45, Delphi −5.28, Borland −5.37, VB6 (full 2^24 state) −5.46. All gibberish.
- Running now (skip-aware, full seed spaces at the 8 section starts): Go → NumPy/Ruby → Java → .NET → Python 3 → Delphi → Borland. Each takes ~1.3–2.6 h. Results are appended to `data/queue/_progress_skip.txt`.
- **Go `math/rand`, skip-aware, all 2^31 seeds × 8 sections × 6 conventions: no key.** Best −5.37 on 120 runes, gibberish. (Took 80 min.)
- **NumPy legacy / Ruby, skip-aware, all 2^32 seeds × 8 sections × 6 conventions: no key.** Best −5.47 on 120 runes, gibberish. (Took 2.6 h; 159,754 head hits.)
  - Caveat: this run, the Go run and the page-start runs fully decoded only the top 5,000 head hits. A true key's head score is typically about −3.4, above every random head seen (best −3.61), so it would almost certainly have been in that top 5,000. Still, from the Java run on, every head hit gets the full decode.
- **Java `java.util.Random` `nextInt(29)`, skip-aware, all 2^32 seeds × 8 sections × 6 conventions, every head hit (158,750) fully decoded: no key.** Best −5.07 on 120 runes, gibberish.

## Round 7 (2026-12-28)
- The .NET section sweep from round 6 died at 78% (1,677,721,600 of 2^31 seeds) when the machine went down. `tools/overnight_skip3.sh` reruns .NET from the start, then Python 3, Delphi and Borland.
- **`tools/skip_classic.py`: the round 1 key families rerun skip-aware.** They were only ever scored rigidly. Cicada's own solved totient page also skipped key positions (plaintext F), so these keys fit the skip model best.
  - Number streams: primes, totient, primes+1, Gematria cycle, Fibonacci, natural numbers, squares, triangular numbers, phi(n), and multiples of 3301 and 1033.
  - Running keys: the 8 corpus books, the LP solved plaintext and the LP ciphertext, each forward and reversed, at every offset.
  - Keywords: 22,294 repeating keywords (corpus words of 3 to 14 runes plus LP-themed words) at every phase.
  - Tried at all 55 LP2 page starts and 8 section starts, under 6 conventions, about 5.4 million key offsets in all.
  - Planted test first: English encrypted skip-style with the totient stream at 3 offsets under 3 conventions was found 9/9 times, and its decode was 97–100% correct.
  - **Result: no key.** Best −5.21 on 120 runes (running key pg2680, rev/atb img21), gibberish. Keywords best −5.69.

## Round 8: OpenPuff, done natively and calibrated (2026-12-28)
- **Builds:** the official site now only offers v4.01 (`dl_openpuff/`). The Wayback Machine has the official `embeddedsw.net/zip/OpenPuff.zip` from 2013 (v4.00, built 2012-09-23) and 2014 (v4.00, rebuilt 2014-04-17), in `dl_openpuff400/`. Windows Defender found nothing in any of them.
- **Version check** (`openpuff_auto/validate.py`): A=33011033, B and C off, MP3 Maximum, on the 2014 Interconnectedness MP3.
  - Both v4.00 builds extract the exact `magicsquares.txt` (434 1311 312 278 966 …).
  - **v4.01 fails with "corrupted stream".** OpenPuff 4.01 cannot read 4.00 data, so any LP test done with today's download is a false negative. *This was already known:* FlareZ123 #1049 (2026-11-15) and a 2021 CTF write-up. Ours is an independent confirmation on Cicada's own MP3. FlareZ123 used real 4.00.
- **Driver** (`openpuff_auto/op.py`): pywinauto, Win32 messages only (posted BM_CLICK, WM_COMMAND IDOK, TVM_SELECTITEM).
  - Works with the display asleep and never moves the mouse.
  - Catches every popup, including the "Task Report" window that follows a successful unhide.
  - Run one instance at a time: parallel instances interfere in the file dialogs.
- **JPEG planted test** (`openpuff_auto/plant.py`): plant.txt was hidden in a copy of page 17 with v4.00 (A=33011033, JPEG Maximum), then unhidden with the sweep driver.
  - **The exact file came back.** Wrong level gave "corrupted stream".
  - This independently confirms FlareZ123's 2026-11-15 native 7-JPEG plant (#1049), which came first.
- **Sweep** (`openpuff_auto/sweep.py`, results in `openpuff_hits/results.tsv`):
  - 2012 v4.00 build; passwords A=33011033 and A=33011103 (B and C off); all 7 JPEG levels.
  - Carriers: the full 56-page chain 17→72, plus each page alone.
  - The planted stego page runs first and last as live controls.

## Paused 2026-12-28 (stopped by the owner for the night)
- OpenPuff sweep: 14 of 800 jobs done, nothing hidden so far (the planted control returned HIT). Resume with `cd openpuff_auto; py -u sweep.py 0 1`; it skips jobs already in results.tsv.
- Transposition-proof search (`tools/skip_transpo.py`): stopped partway through the number streams. No key so far: best −3.58, where a true key scores ≈ −2.95. Rerun it in full.
- Random-number generator queue: the .NET section sweep was interrupted again. Rerun `tools/overnight_skip3.sh`.
- Start long jobs at Idle priority. At normal priority they use 100% CPU and make the keyboard lag.
- Resumed 2026-12-28 late evening with every job at Idle priority. OpenPuff phase 2 (`openpuff_auto/passwords_phase2.txt`) has 21 more passwords: 3301/1033 variants, LP words, the ASCII-decimal form of 33011033. Each runs at Maximum and Medium on every page and on the chain. `run_phase2.sh` starts it once phase 1 ends, then fills any gaps in phase 1.
- Checked `Openpuff_for_experts_Cicada_3301.pdf`: it covers the 2012 puzzle and the fake "clevcode" 3301 trail, and gives no genuine password. The only genuine Cicada OpenPuff use on record is still the 2014 MP3, with A=33011033.
- **Round 10 (2026-12-28): Python 2.7 generator.** `gen_sweep.py` gid 7 `py27`: `random.seed(int)` plus `randint(0,28)`, i.e. `int(random()*29)`, which uses 2 MT outputs per key. It differs from the Py3 bit-rejection mapping, so the py3 sweep never covered it.
  - Matches CPython on 8 seeds.
  - A skip-aware plant (seed 3301033, 2 skips) ranks #1 of 4M seeds.
  - Dukotah's Py2.7 2^32 grind is parked at 0.5% (R25).
  - Queue: `tools/overnight_py27.sh`.
  - **Pitfall:** numba's `cache=True` does not notice changes in callees in other modules. After editing `gen_sweep.py`, delete `tools/__pycache__/gen_sweep_skip.*.nbi/.nbc`, or the old dispatcher runs silently.
- py27 skip-aware, seeds 0..2^24 × 55 page starts × 6 conventions: **no key**. Best −5.25 on 120 runes, gibberish. Full 2^32 at the section starts is running.
- **Ledger check (2026-12-28):** pnotisdev's registry (`docs/registry.toml`, rows `prng-bg`, `open-bg-sections`, `prng-ms`) already sweeps PHP, glibc, .NET, py3, mt32, mt31, Java, MSVC, drand48 and Ruby over all 2^32 seeds at every section, plus millisecond timestamps for 2012-14, on a GPU. Those runs are skip-aware per RiskAverseTech §41.
  - So I stopped our .NET and Py3 section runs as duplicates. Our earlier Java and NumPy/Ruby runs were also duplicates, though they're consistent.
  - Py2.7 is probably covered by one of their "two key maps"; ours keeps running at the back of the line.
  - Not in any ledger, so queued in `tools/overnight_unique.sh`: Delphi `Random`, Borland C `rand` (22695477, ≠ MSVC), V8 `Math.random` (2012-14 and 2014-15). All full-state, skip-aware.
  - Go math/rand (done, round 6) is also absent from their lists.
- **OpenPuff can't be excluded structurally (unlike OutGuess):** after a v4.00 JPEG hide, the APP0, the APP2 ICC profile and both DQT tables are byte-identical to the original. Only the entropy-coded data changes (+56 bytes). The headers can't tell us whether an LP2 page went through OpenPuff, so the native sweep is the only test.
- **DJU BEI (2026-12-28):** the only repeated 6-gram in LP2 (0.14 expected) is two 3-rune words, "DJU BEI", at 6546 (section 13, offset 28) and at **the very end of the book** (12941-12946). It doesn't sit at the same section or page offset. The drift-tolerant two-time-pad test (`tools/djubei_ttp.py`) shows nothing (z −0.9 to +0.2), but its power is only 8% on planted cases (`djubei_power.py`), so the result is **inconclusive**. pnotisdev has the row `djubei-reuse`.
- **OpenPuff phase 1 complete (2026-12-28):** 747 uncovered combinations, all 'corrupted stream'. They cover single pages 17-72 at the 6 non-Medium levels, the 58-chain at 5 levels, and the 33011103 typo. The control HITs at both start and end, so the pipeline stayed sound throughout. Phase 2 (21 extra passwords) is running.
- **Phase 2 fix:** the first launch ran 0 jobs because sweep.py had no PHASE=2 branch. I added `jobs2()` and skipped the comment line in the password list. That's 2,396 jobs: 21 passwords at Maximum and Medium, the 56-page chain plus single pages, with controls at both ends.
- **Delphi Random, full 2^32 state, every section, skip-aware (2026-12-28): no key.** Best long score is −5.202 (random ≈ −5.2 on this window; English ≈ −3.5). First in any public ledger.
- **Python 2.7 int(random()*29), full 2^32 seeds, every section, skip-aware: no key.** Best score −5.219, which is random level.
- **Round 56 / C32 pilot (T7 model comparison), 2026-12-28:** LP2's doublet-gap clustering (T7 = 0.379) is **not explained by sessions, partial reset or drift**.
  - No class beats a constant rate on the real stream (best −0.05 nats).
  - In T7-matched plants these mechanisms beat constant rate by at least 3 nats 86-94% of the time, and 0/300 score as low as LP2. Chance-T7 plants score that low 4% of the time.
  - Most of T7 comes from one quiet stretch, runes 2739-4379.
  - Exploratory, disclosed. See `round56/M1-class-comparison/PILOT_RESULTS.md`.
- **Round 56 M2:** `round56/M2-prediction-check/t7_prediction_check.py` is built. Self-test OK; it wrongly fails a true key 2/100 times.
