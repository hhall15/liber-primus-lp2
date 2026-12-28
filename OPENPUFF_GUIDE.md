# OpenPuff test on the unsolved pages (to be done by hand)

## Why this is worth doing
- Cicada used OpenPuff in 2014: `magicsquares.txt` was hidden in "3301 - Interconnectedness.mp3" with password A = `33011033` (B and C turned off, MP3 bit selection "Maximum").
- The FlareZ123 project ran the real OpenPuff v4.00 on all 58 unsolved page images (github.com/FlareZ123/liber-primus, issue #39). They only tested:
  - password `33011033`
  - the **JPEG "Medium"** bit-selection level, one image at a time, plus a few image chains
- Never tested on the pages:
  - **password `33011103`** (the variant in iBotPeaches' 2014 notes)
  - **the other JPEG bit-selection levels**, especially "Maximum", which the 2014 MP3 used
- OpenPuff is a Windows-only GUI program, so a person has to do this. No script can.

## Files (already on your PC)
- Test file: `C:\path\to\cicada\archive\iddqd\iddqd-master\2014\05\3301 - Interconnectedness.mp3` (MD5 7638414d35f416084b7ddcc94aa53685)
- Unsolved pages: `C:\path\to\cicada\archive\iddqd\iddqd-master\liber-primus__images--full\17.jpg` to `72.jpg`
  - 73.jpg ("AN END") and 74.jpg ("PARABLE") are the two solved LP2 pages.
  - 00.jpg to 16.jpg are the older, solved LP1 pages.

## Step 1: get OpenPuff
- The official site is embeddedsw.net (the OpenPuff page).
- The 2014 extraction is reported to need **v4.00**; newer versions may not read it. If the official site only offers v4.01, try it and let Step 2 tell you whether it works.
- Download only from the official site and scan the file. OpenPuff is portable (an unzipped folder with no installer).

## Step 2: check your setup with the known 2014 file
1. Open OpenPuff and click **Unhide**.
2. Password A: `33011033`. Untick the boxes for passwords B and C.
3. Click **Add carriers** and choose the Interconnectedness MP3.
4. Under bit selection options, set **MP3 = Maximum (1/2)**.
5. Click **Unhide!** and choose an output folder.
6. Expected: `magicsquares.txt`, 745 bytes, containing three magic squares that start `434 1311 312 278 966`.

If you don't get that file, your OpenPuff version can't reproduce 2014. Stop here and try another version.

## Step 3: the untested combinations on the unsolved pages
Run each combination below on these pages, **one image at a time**:
- `17.jpg`: the first unsolved page
- `33.jpg`: the first grayscale-encoded page
- `72.jpg`: the last unsolved page
- `57.jpg`

For each page:
1. Click **Unhide**. Password A: one of the passwords below. Untick B and C.
2. Add a single page JPEG as the carrier.
3. Set **JPEG** bit selection to one level from the list.
4. Click **Unhide!** "Task interrupted / corrupted stream" means no data under that combination. Any file that comes out is a hit.

| Password A | JPEG bit-selection levels to try |
|---|---|
| `33011103` | Maximum, High, Medium, Low, Minimum (every level shown) |
| `33011033` | Maximum, High, Low, Minimum (Medium was already done) |

If you have time, also try one **multi-carrier** run with each password at the Maximum level: add 17.jpg to 72.jpg in filename order. OpenPuff can spread data across several files, and the order matters.

## If anything comes out
Don't edit it. Copy it into `C:\path\to\cicada\openpuff_hits\` and tell me which page, password and level produced it.
