"""Skip-aware PRNG seed/state sweep (anti-doublet key-skip model; ~97% power vs ~55% for rigid decoding, per test_skipaware.py).
GEN in: java dotnet javams py3 numpy go ruby(=numpy) | v8old v8new delphi borland vb6
Env: GEN, LO, HI, STARTS (sections|pages), THR."""
import os, sys, time
import numpy as np
from numba import njit, prange
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lp import to_latin
from prng_numba import table
from gen_sweep import gen_keys, starts, GO_COOKED, GO_POW, GIDS as G1
from gen_sweep2 import keys2, GIDS as G2
from py3_mt_sweep import base_state
from skipaware import skip_score, skip_decode, KX

ALL = dict(G1); ALL.update({k: 10 + v for k, v in G2.items()})


@njit(cache=True)
def any_keys(gid, seed, K, base, mt, rf, COOK, POW):
    if gid >= 10:
        keys2(gid - 10, seed, K)
    else:
        gen_keys(gid, seed, K, base, mt, rf, COOK, POW)


@njit(parallel=True, cache=True)
def sweep(gid, lo, hi, c, T, thr, hs, hv, hsc, cnt, base, COOK, POW):
    nseg = 64
    per = (hi - lo + nseg - 1) // nseg
    for g in prange(nseg):
        mt = np.zeros(624, dtype=np.int64); K = np.zeros(KX, dtype=np.int64); rf = np.zeros(1, dtype=np.int64)
        si = np.zeros(64, dtype=np.int64); ss = np.zeros(64, dtype=np.int64); ssc = np.zeros(64)
        sa = np.zeros(64, dtype=np.int64); sb = np.zeros(64, dtype=np.int64)
        a = lo + g * per; b = min(hi, a + per)
        for seed in range(a, b):
            any_keys(gid, seed, K, base, mt, rf, COOK, POW)
            for vv in range(6 * c.shape[0]):
                var = vv % 6; sidx = vv // 6
                sc = skip_score(c[sidx], K, var // 2, var % 2, T, si, ss, ssc, sa, sb)
                if sc > thr:
                    j = cnt[g]
                    if j < hs.shape[1]:
                        hs[g, j] = seed; hv[g, j] = vv; hsc[g, j] = sc; cnt[g] = j + 1


if __name__ == "__main__":
    gname = os.environ["GEN"]; gid = ALL["numpy" if gname == "ruby" else gname]
    lo = int(os.environ.get("LO", "0")); hi = int(os.environ["HI"])
    kind = os.environ.get("STARTS", "sections"); thr = float(os.environ.get("THR", "-4.0"))
    ST = starts(kind); c = np.array([r[:24] for _, r in ST], dtype=np.int64)
    T = table(); base = base_state()
    print(f"SKIP-AWARE gen={gname} seeds [{lo},{hi}) starts={kind} ({len(ST)}) thr={thr}", flush=True)
    chunk = 2 ** 24 if kind == "pages" else 2 ** 26
    allhits = []; t0 = time.time()
    for a in range(lo, hi, chunk):
        b = min(hi, a + chunk)
        hs = np.zeros((64, 8192), dtype=np.int64); hv = np.zeros((64, 8192), dtype=np.int64); hsc = np.zeros((64, 8192)); cnt = np.zeros(64, dtype=np.int64)
        sweep(gid, a, b, c, T, thr, hs, hv, hsc, cnt, base, GO_COOKED, GO_POW)
        for g in range(64):
            for j in range(min(cnt[g], 8192)):
                allhits.append((hsc[g, j], int(hs[g, j]), int(hv[g, j])))
        if (a // chunk) % 8 == 0 or b == hi:
            print(f"{b}/{hi} seeds {time.time()-t0:.0f}s hits={len(allhits)} overflow={int((cnt>8192).sum())}", flush=True)
    allhits.sort(reverse=True)
    ver = []; mt = np.zeros(624, dtype=np.int64); rf = np.zeros(1, dtype=np.int64)
    for sc, seed, vv in allhits:
        var = vv % 6; lab, runes = ST[vv // 6]; n = min(120, len(runes))
        cc = np.array(runes[:n], dtype=np.int64)
        K = np.zeros(n + 60, dtype=np.int64); any_keys(gid, seed, K, base, mt, rf, GO_COOKED, GO_POW)
        P = skip_decode(cc, K, var // 2, var % 2, T, n)
        ver.append((float(T[P[:-2] * 841 + P[1:-1] * 29 + P[2:]].mean()), sc, seed, ["sub", "sub/atb", "add", "add/atb", "rev", "rev/atb"][var] + " " + lab, to_latin(P[:60])))
    ver.sort(reverse=True)
    print("TOP after 120-rune skip-aware decode (English ~ -3.5, random ~ -6.8):")
    for v in ver[:12]:
        print(f"  long={v[0]:.3f} head={v[1]:.3f} seed={v[2]} {v[3]} :: {v[4]}")
