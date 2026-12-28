"""Round 9: transposition-proof skip-aware search.
Model: plaintext is transposed (any permutation), then encrypted with a key stream under the anti-doublet skip rule.
Trigram scoring is useless on transposed text, but rune frequencies survive any transposition.
Decoder: Viterbi over "skips so far" (state s); a skip may only happen where re-encrypting with the previous key value would
have produced a doublet. Emission = English rune unigram log-prob. Score = mean log-prob over W runes (z vs. random).
Keys: number streams, LP plaintext/ciphertext, repeating keywords (same families as round 7)."""
import os, sys, time, math
import numpy as np
from numba import njit, prange
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")
from lp import to_latin
from gen_sweep import starts
from skip_classic import build_streams, build_keywords
from skipaware import dec, enc

W = int(os.environ.get("W", "300")); SMAX = 24


def unigram(streams):
    cnt = np.ones(29)
    for k, v in streams.items():
        if k.startswith("pg") and not k.endswith("_rev"):
            cnt += np.bincount(v, minlength=29)
    p = cnt / cnt.sum()
    return np.log(p), p


@njit(cache=True)
def viterbi(c, K, cm, atb, U, n):
    NEG = -1e18
    dp = np.full(SMAX + 1, NEG); dp[0] = 0.0
    nd = np.empty(SMAX + 1)
    for i in range(n):
        for s in range(SMAX + 1): nd[s] = NEG
        for s in range(SMAX + 1):
            if dp[s] == NEG: continue
            # no skip
            y = dec(c[i], K[i + s], cm); p = 28 - y if atb == 1 else y
            v = dp[s] + U[p]
            if v > nd[s]: nd[s] = v
            # skip (only where the un-skipped value would have made a doublet)
            if i > 0 and s < SMAX:
                y1 = dec(c[i], K[i + s + 1], cm)
                if enc(y1, K[i + s], cm) == c[i - 1]:
                    p1 = 28 - y1 if atb == 1 else y1
                    v1 = dp[s] + U[p1]
                    if v1 > nd[s + 1]: nd[s + 1] = v1
        for s in range(SMAX + 1): dp[s] = nd[s]
    b = NEG
    for s in range(SMAX + 1):
        if dp[s] > b: b = dp[s]
    return b / n


@njit(parallel=True, cache=True)
def sweep(ks, c, U, n, out):
    n_off = ks.shape[0] - n - SMAX - 1
    for off in prange(n_off):
        K = ks[off:off + n + SMAX + 1]
        best = -99.0; bv = 0
        for vv in range(6 * c.shape[0]):
            var = vv % 6
            sc = viterbi(c[vv // 6], K, var // 2, var % 2, U, n)
            if sc > best: best = sc; bv = vv
        out[off, 0] = best; out[off, 1] = bv


def planted_test(streams, U, P):
    """English, columnar-transposed, skip-encrypted with the totient stream: must rank #1 vs. all offsets."""
    rng = np.random.default_rng(7)
    lp = streams["LP_plain"]; plain = lp[100:100 + W]
    cols = 7; order = rng.permutation(cols)
    tr = np.concatenate([plain[j::cols] for j in order])
    ks = streams["totient"]; off = 1500; c = []; t = off
    for p in tr:
        y = (p + ks[t]) % 29
        if c and y == c[-1] and rng.random() < .85: t += 1; y = (p + ks[t]) % 29
        c.append(y); t += 1
    c = np.array([c], dtype=np.int64)
    out = np.zeros((ks.shape[0], 2)); sweep(ks, c, U, W, out)
    sc = out[:ks.shape[0] - W - SMAX - 1, 0]
    rank = int((sc > sc[off]).sum()) + 1
    print(f"PLANTED (transposed, skip-encrypted, totient@{off}): score {sc[off]:.3f}, rank {rank}/{sc.size}, "
          f"best other {np.sort(sc)[-2] if rank==1 else sc.max():.3f}, median {np.median(sc):.3f}", flush=True)


if __name__ == "__main__":
    t0 = time.time()
    streams, lp_plain = build_streams()
    U, P = unigram(streams)
    Hrand = float(np.log(P).mean()) ; Heng = float((P * np.log(P)).sum())
    print(f"unigram: English expect {Heng:.3f}/rune, random-uniform text expect {Hrand:.3f}/rune, W={W}", flush=True)
    planted_test(streams, U, P)
    if os.environ.get("TEST_ONLY"): sys.exit()
    ST = [s for s in starts("sections")] + [s for s in starts("pages")]
    ST = [(l, r) for l, r in ST if len(r) >= W]
    c = np.array([r[:W] for _, r in ST], dtype=np.int64)
    res = []
    fams = {k: v for k, v in streams.items() if not k.startswith("pg")}
    for name, ks in fams.items():
        if ks.shape[0] < W + SMAX + 2: ks = np.tile(ks, (W + SMAX + 2) // ks.shape[0] + 2)
        out = np.zeros((ks.shape[0], 2)); sweep(ks, c, U, W, out)
        m = ks.shape[0] - W - SMAX - 1
        for off in np.argsort(-out[:m, 0])[:5]: res.append((out[off, 0], name, int(off), int(out[off, 1])))
        print(f"  {name:14s} offsets={m:>7d} best={out[:m,0].max():.3f}  {time.time()-t0:.0f}s", flush=True)
    kw = build_keywords(lp_plain); n = 0
    for r, w in kw.items():
        tile = np.array(list(r) * ((W + SMAX + 2) // len(r) + 3), dtype=np.int64)[:W + SMAX + 2 + len(r)]
        out = np.zeros((tile.shape[0], 2)); sweep(tile, c, U, W, out)
        m = tile.shape[0] - W - SMAX - 1
        j = int(np.argmax(out[:m, 0])); res.append((out[j, 0], "kw:" + w, j, int(out[j, 1]))); n += 1
        if n % 5000 == 0: print(f"  keywords {n}/{len(kw)} {time.time()-t0:.0f}s", flush=True)
    res.sort(reverse=True)
    print("TOP (English unigram ~%.3f; random ~%.3f):" % (Heng, Hrand))
    for sc, name, off, vv in res[:20]:
        print(f"  {sc:.3f} {name} off={off} {['sub','sub/atb','add','add/atb','rev','rev/atb'][vv%6]} {ST[vv//6][0]}")
    print(f"DONE {time.time()-t0:.0f}s")
