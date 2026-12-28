"""Full-state sweeps of small-state generators (covers every seeding, including unseeded/time-seeded use):
  v8old : V8 2012-2014 (Node 0.10 / Chrome <=37) Math.random, MWC: s0=18273*(s0&0xFFFF)+(s0>>16); bits=(s0<<14)+(s1&0x3FFFF)
  v8new : V8 2014-2015 JS MathRandom: r0=18030*(r0&0xFFFF)+(r0>>16); bits=(r0<<16)+(r1&0xFFFF)
          key = floor(Math.random()*29) = (bits*29)>>32. The s1 contribution is ignored (set to mid-range);
          it changes a key value only when bits fall within 2^18 (old) / 2^16 (new) of a bucket edge.
  delphi: RandSeed := RandSeed*134775813+1; Random(29) = (RandSeed*29) shr 32  (2^32 states)
  borland: x = x*22695477+1; rand() = (x>>16)&0x7FFF; key = rand()%29        (2^32 states)
  vb6   : x = (x*0x43FD43FD + 0xC39EC3) & 0xFFFFFF; Int(Rnd*29) = (x*29)>>24   (2^24 states)
Env: GEN, LO, HI, STARTS (sections|pages), THR."""
import os, sys, time
import numpy as np
from numba import njit, prange
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lp import to_latin
from prng_numba import table
from gen_sweep import starts

GIDS = {"v8old": 0, "v8new": 1, "delphi": 2, "borland": 3, "vb6": 4}


@njit(cache=True)
def keys2(gid, state, K):
    s = state
    for i in range(K.shape[0]):
        if gid == 0:
            s = 18273 * (s & 0xFFFF) + (s >> 16)
            bits = (((s << 14) & 0xFFFFFFFF) + 0x20000) & 0xFFFFFFFF
            K[i] = (bits * 29) >> 32
        elif gid == 1:
            s = (18030 * (s & 0xFFFF) + (s >> 16)) & 0xFFFFFFFF
            bits = (((s << 16) & 0xFFFFFFFF) + 0x8000) & 0xFFFFFFFF
            K[i] = (bits * 29) >> 32
        elif gid == 2:
            s = (s * 134775813 + 1) & 0xFFFFFFFF
            K[i] = (s * 29) >> 32
        elif gid == 3:
            s = (s * 22695477 + 1) & 0xFFFFFFFF
            K[i] = ((s >> 16) & 0x7FFF) % 29
        else:
            s = (s * 0x43FD43FD + 0xC39EC3) & 0xFFFFFF
            K[i] = (s * 29) >> 24


@njit(parallel=True, cache=True)
def sweep(gid, lo, hi, c, T, thr, hs, hv, hsc, cnt):
    nseg = 64
    per = (hi - lo + nseg - 1) // nseg
    for g in prange(nseg):
        K = np.zeros(24, dtype=np.int64); P = np.zeros(24, dtype=np.int64)
        a = lo + g * per; b = min(hi, a + per)
        for seed in range(a, b):
            keys2(gid, seed, K)
            for vv in range(6 * c.shape[0]):
                var = vv % 6; sidx = vv // 6; cm = var // 2; atb = var % 2
                for i in range(24):
                    x = c[sidx, i]; kk = K[i]
                    if cm == 0: y = (x - kk) % 29
                    elif cm == 1: y = (x + kk) % 29
                    else: y = (kk - x) % 29
                    P[i] = 28 - y if atb == 1 else y
                tot = 0.0
                for i in range(22):
                    tot += T[P[i] * 841 + P[i + 1] * 29 + P[i + 2]]
                sc = tot / 22
                if sc > thr:
                    j = cnt[g]
                    if j < hs.shape[1]:
                        hs[g, j] = seed; hv[g, j] = vv; hsc[g, j] = sc; cnt[g] = j + 1


def v8_selfcheck():
    """Agreement of the s0-only approximation with the true two-state generator."""
    import random
    agree = tot = 0
    for _ in range(2000):
        s0 = random.randrange(1, 2**32); s1 = random.randrange(1, 2**32)
        K = np.zeros(30, dtype=np.int64); keys2(0, s0, K)
        a, b = s0, s1
        for i in range(30):
            a = 18273 * (a & 0xFFFF) + (a >> 16); b = 36969 * (b & 0xFFFF) + (b >> 16)
            bits = ((a << 14) + (b & 0x3FFFF)) & 0xFFFFFFFF
            true = int((bits / 2**32) * 29)
            agree += (true == K[i]); tot += 1
    return agree / tot


if __name__ == "__main__":
    print(f"V8 s0-only approximation agrees with the full generator on {v8_selfcheck():.4%} of key values", flush=True)
    gname = os.environ["GEN"]; gid = GIDS[gname]
    lo = int(os.environ.get("LO", "0")); hi = int(os.environ["HI"])
    kind = os.environ.get("STARTS", "sections"); thr = float(os.environ.get("THR", "-4.0"))
    ST = starts(kind); c = np.array([r[:24] for _, r in ST], dtype=np.int64); T = table()
    print(f"gen={gname} states [{lo},{hi}) starts={kind} ({len(ST)})", flush=True)
    chunk = 2 ** 24 if kind == "pages" else 2 ** 26
    allhits = []; t0 = time.time()
    for a in range(lo, hi, chunk):
        b = min(hi, a + chunk)
        hs = np.zeros((64, 8192), dtype=np.int64); hv = np.zeros((64, 8192), dtype=np.int64); hsc = np.zeros((64, 8192)); cnt = np.zeros(64, dtype=np.int64)
        sweep(gid, a, b, c, T, thr, hs, hv, hsc, cnt)
        for g in range(64):
            for j in range(min(cnt[g], 8192)):
                allhits.append((hsc[g, j], int(hs[g, j]), int(hv[g, j])))
        if (a // chunk) % 8 == 0 or b == hi:
            print(f"{b}/{hi} {time.time()-t0:.0f}s hits={len(allhits)} overflow={int((cnt>8192).sum())}", flush=True)
    allhits.sort(reverse=True); ver = []
    for sc, seed, vv in allhits[:4000]:
        var = vv % 6; lab, runes = ST[vv // 6]; c48 = np.array(runes[:48], dtype=np.int64)
        K = np.zeros(48, dtype=np.int64); keys2(gid, seed, K)
        cm, atb = var // 2, var % 2
        y = (c48 - K) % 29 if cm == 0 else (c48 + K) % 29 if cm == 1 else (K - c48) % 29
        P = 28 - y if atb else y
        ver.append((float(T[P[:-2] * 841 + P[1:-1] * 29 + P[2:]].mean()), sc, seed, ["sub", "sub/atb", "add", "add/atb", "rev", "rev/atb"][var] + " " + lab, to_latin(P)))
    ver.sort(reverse=True)
    print("TOP after 48-rune verification (English ~ -3.5, random ~ -6.8):")
    for v in ver[:12]:
        print(f"  long={v[0]:.3f} head={v[1]:.3f} state={v[2]} {v[3]} :: {v[4]}")
