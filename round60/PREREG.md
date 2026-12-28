# Round 60 / C36, lane T1 shard: blind read of book pages 14-18 (claimant @hhall15)

**Reader:** Anthropic Claude (Claude Code, model claude-opus-5-5). A model family not yet used as a reader in #18 or #90. Same-family reads count as one reader.

**Images:** relikd LiberPrayground `pages/p14.jpg` to `p18.jpg` (2400×3600). SHA-1 values are in `relikd/SHA1SUMS`.

**Blindness:**
- The reader has not opened the canon for these five pages.
- Disclosed: in a pilot it compared its read of the FIRST LINE of book page 13 against the canon (54% raw agreement at low zoom). That is why page 13 is excluded.
- The canon stays closed until all five pages are transcribed and their files hashed. It is opened only through `challenges/c4_transcription.py`.

**Protocol:**
- Each text line is cropped at full resolution with ≥ 40 px padding, split into segments of about 6 glyphs, and upscaled 2×.
- The reader writes the runes, `-` for word dots and `.` for clause marks. Unreadable glyphs are written `?` and never guessed.
- Lines and segments are written in order to `read_p<N>.txt`. The sha256 of all five files is posted on #90 before scoring.

**Stop rule (Q5):** if, after scoring, agreement on the first two pages is below 90%, stop, report, and don't scale.

**Not done here:** the plant check (5 altered glyphs). The reader can't be blind to its own plant, so I'm asking the coordinator for a sealed altered image.
