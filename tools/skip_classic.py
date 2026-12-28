"""Round 7: skip-aware re-run of the round-1 attacks the skip model never touched.
Keys: number streams (primes, totient, ...), running keys (corpus books, LP solved plaintext, LP ciphertext,
forward and reversed), and repeating keywords (every word in LP plaintext + corpus, 3..14 runes, every phase).
Every LP2 page start (55) and section start (8), 6 cipher conventions, skip-aware head score (24 runes),
then full 120-rune skip-aware decode of everything above threshold."""
import os, re, sys, glob, time, math
from itertools import islice
import numpy as np
from numba import njit, prange
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")
from lp import LAT, PRIMES, load_sections, runes_only, atbash, shift, prime_gen, to_latin
from prng_numba import table
from gen_sweep import starts
from skipaware import skip_score, skip_decode, KX

THR = float(os.environ.get("THR", "-4.0"))
HERE = os.path.dirname(os.path.abspath(__file__))


def translit(word):  # copy of build_lm.translit (importing build_lm rebuilds the LM)
    w = word.upper().replace("QU", "CW").replace("Q", "C").replace("K", "C").replace("V", "U").replace("Z", "S")
    out = []; i = 0
    while i < len(w):
        for L in (3, 2, 1):
            t = w[i:i + L]
            if L == 3 and t == "ING": out.append(21); i += 3; break
            if L == 2 and t in ("TH", "EO", "NG", "OE", "AE", "IA", "IO", "EA"):
                out.append({"IO": 27}.get(t, LAT.index(t) if t in LAT else 27)); i += 2; break
            if L == 1 and t in LAT: out.append(LAT.index(t)); i += 1; break
        else: i += 1
    return out


def build_streams():
    """Long key arrays; every offset is a candidate key start."""
    ks = {}
    P = list(islice(prime_gen(), 30000))
    ks["primes"] = P; ks["totient"] = [p - 1 for p in P]; ks["primes+1"] = [p + 1 for p in P]
    ks["prime_idx"] = [PRIMES.index(p) if p in PRIMES else 0 for p in P[:29]] * 1000
    ks["gp_cycle"] = [PRIMES[i % 29] for i in range(30000)]
    f = [0, 1]
    while len(f) < 30000: f.append((f[-1] + f[-2]) % 29)
    ks["fib"] = f
    ks["nat"] = list(range(30000)); ks["squares"] = [i * i for i in range(30000)]
    ks["tri"] = [i * (i + 1) // 2 for i in range(30000)]
    ks["phi(n)"] = [sum(1 for k in range(1, n + 1) if math.gcd(k, n) == 1) for n in range(1, 4000)]
    ks["3301x"] = [(3301 * i) for i in range(30000)]; ks["1033x"] = [(1033 * i) for i in range(30000)]
    # LP solved plaintext and full ciphertext
    S = load_sections()
    lp_plain = []
    for i, fn in [(0, atbash), (2, lambda c: c), (3, lambda c: shift(atbash(c), -3)), (4, lambda c: c), (6, lambda c: c), (17, lambda c: c)]:
        lp_plain += fn(runes_only(S[i]))
    ks["LP_plain"] = lp_plain
    allc = []
    for s in S: allc += runes_only(s)
    ks["LP_cipher"] = allc
    for fn in glob.glob(os.path.join(HERE, "..", "corpus", "*.txt")):
        t = open(fn, encoding="utf-8", errors="ignore").read().split("*** START", 1)[-1].split("*** END", 1)[0]
        seq = []
        for w in re.findall(r"[A-Za-z]+", t): seq += translit(w)
        ks[os.path.basename(fn)] = seq
    for name in list(ks):
        if name.startswith("LP") or name.startswith("pg"): ks[name + "_rev"] = ks[name][::-1]
    return {k: np.array([x % 29 for x in v], dtype=np.int64) for k, v in ks.items()}, lp_plain


def build_keywords(lp_plain):
    """Repeating keywords: rune words from the LP solved text + corpus words, 3..14 runes."""
    words = set()
    S = load_sections()
    # LP solved plaintext words, from the raw text's word separators
    txt = open(os.path.join(HERE, "..", "data", "lp.txt"), encoding="utf-8").read()
    for fn in glob.glob(os.path.join(HERE, "..", "corpus", "*.txt")):
        t = open(fn, encoding="utf-8", errors="ignore").read()
        for w in re.findall(r"[A-Za-z]{3,}", t): words.add(w.upper())
    for w in ["DIVINITY", "FIRFUMFERENFE", "CICADA", "PRIMUS", "LIBER", "INSTAR", "EMERGENCE", "CIRCUMFERENCE",
              "KOAN", "WISDOM", "PILGRIM", "PARABLE", "SACRED", "ENLIGHTENMENT", "THIRTYTHREEOHONE", "INTUS",
              "MOBIUS", "TUNNELING", "SURFACE", "CONSUMPTION", "PRESERVATION", "ADHERENCE", "SELF"]:
        words.add(w)
    out = {}
    for w in words:
        r = translit(w)
        if 3 <= len(r) <= 14: out[tuple(r)] = w
    return out


@njit(parallel=True, cache=True)
def sweep_stream(ks, c, T, thr, hits, cnt):
    n_off = ks.shape[0] - KX
    nseg = hits.shape[0]
    per = (n_off + nseg - 1) // nseg
    for g in prange(nseg):
        si = np.zeros(64, dtype=np.int64); ss = np.zeros(64, dtype=np.int64); ssc = np.zeros(64)
        sa = np.zeros(64, dtype=np.int64); sb = np.zeros(64, dtype=np.int64)
        a = g * per; b = min(n_off, a + per)
        for off in range(a, b):
            K = ks[off:off + KX]
            for vv in range(6 * c.shape[0]):
                var = vv % 6
                sc = skip_score(c[vv // 6], K, var // 2, var % 2, T, si, ss, ssc, sa, sb)
                if sc > thr:
                    j = cnt[g]
                    if j < hits.shape[1]:
                        hits[g, j, 0] = off; hits[g, j, 1] = vv; hits[g, j, 2] = int(sc * 1e6)
                    cnt[g] = j + 1


def run_stream(name, ks, c, T, ST, out):
    if ks.shape[0] < KX + 1: return 0
    hits = np.zeros((48, 4096, 3), dtype=np.int64); cnt = np.zeros(48, dtype=np.int64)
    sweep_stream(ks, c, T, THR, hits, cnt)
    n = 0
    for g in range(48):
        for j in range(min(cnt[g], 4096)):
            off, vv, sc = hits[g, j]
            out.append((sc / 1e6, name, int(off), int(vv))); n += 1
    return n


def verify(cands, keyfor, ST, T, top=15):
    ver = []
    for sc, name, off, vv in cands:
        var = vv % 6; lab, runes = ST[vv // 6]; n = min(120, len(runes))
        cc = np.array(runes[:n], dtype=np.int64)
        K = keyfor(name, off, n + 60)
        if K is None or len(K) < n + 60: continue
        P = skip_decode(cc, K, var // 2, var % 2, T, n)
        ver.append((float(T[P[:-2] * 841 + P[1:-1] * 29 + P[2:]].mean()), sc, name, off,
                    ["sub", "sub/atb", "add", "add/atb", "rev", "rev/atb"][var] + " " + lab, to_latin(P[:60])))
    ver.sort(reverse=True)
    for v in ver[:top]:
        print(f"  long={v[0]:.3f} head={v[1]:.3f} key={v[2]} off={v[3]} {v[4]} :: {v[5]}", flush=True)
    return ver


if __name__ == "__main__":
    T = table(); t0 = time.time()
    ST = starts("pages") + starts("sections")
    c = np.array([r[:24] for _, r in ST], dtype=np.int64)
    streams, lp_plain = build_streams()
    print(f"ROUND 7 skip-aware classic keys: {len(ST)} starts x 6 conventions, thr={THR}", flush=True)
    # ---- 1) streams / running keys (every offset)
    cands = []
    for name, ks in streams.items():
        n = run_stream(name, ks, c, T, ST, cands)
        print(f"  {name:18s} offsets={ks.shape[0]:>8d} hits={n:>6d}  {time.time()-t0:.0f}s", flush=True)
    cands.sort(reverse=True)
    print(f"STREAMS: {len(cands)} head hits; full decode of all:", flush=True)
    verify(cands, lambda nm, off, L: streams[nm][off:off + L], ST, T)
    # ---- 2) repeating keywords (every phase): tile each word, sweep phases 0..len-1
    kw = build_keywords(lp_plain)
    print(f"KEYWORDS: {len(kw)} distinct rune keys", flush=True)
    kcands = []; tiles = {}
    for r, w in kw.items():
        tile = np.array(list(r) * (KX // len(r) + 3), dtype=np.int64)[:KX + len(r)]
        hits = np.zeros((48, 64, 3), dtype=np.int64); cnt = np.zeros(48, dtype=np.int64)
        sweep_stream(tile, c, T, THR, hits, cnt)
        for g in range(48):
            for j in range(min(cnt[g], 64)):
                off, vv, sc = hits[g, j]
                kcands.append((sc / 1e6, w, int(off), int(vv))); tiles[w] = r
    kcands.sort(reverse=True)
    print(f"KEYWORDS: {len(kcands)} head hits ({time.time()-t0:.0f}s); full decode of all:", flush=True)
    verify(kcands, lambda w, off, L: np.array((list(tiles[w]) * (L // len(tiles[w]) + 2))[off:off + L], dtype=np.int64), ST, T)
    print(f"DONE {time.time()-t0:.0f}s", flush=True)
