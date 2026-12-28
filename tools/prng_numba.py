"""Numba-compiled exhaustive seed sweeps: java.util.Random (2^32 int seeds) and .NET Framework System.Random (2^31 seeds).
Keystream = idiomatic nextInt(29) / Next(29). Decrypt head of an LP2 section under 6 conventions, trigram-score, keep hits."""
import os, sys, time
import numpy as np
from numba import njit, prange
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lp import load_sections, runes_only, load_quads, to_latin

H = 24
MBIG = 2147483647
MSEED = 161803398


def table():
    q = load_quads(); T = np.full(29 ** 3, q["_floor"], dtype=np.float64)
    for k, v in q.items():
        if k != "_floor": T[k[0] * 841 + k[1] * 29 + k[2]] = v
    return T


@njit(cache=True)
def java_keys(seed, out, n):
    s = (seed ^ 0x5DEECE66D) & 0xFFFFFFFFFFFF
    i = 0
    while i < n:
        s = (s * 0x5DEECE66D + 0xB) & 0xFFFFFFFFFFFF
        bits = s >> 17
        val = bits % 29
        if bits - val + 28 >= 2147483648:  # int overflow -> rejection in Java's nextInt(bound)
            continue
        out[i] = val; i += 1


@njit(cache=True)
def java_first_int(seed):
    s = (seed ^ 0x5DEECE66D) & 0xFFFFFFFFFFFF
    s = (s * 0x5DEECE66D + 0xB) & 0xFFFFFFFFFFFF
    v = s >> 16
    return v - 4294967296 if v >= 2147483648 else v


@njit(cache=True)
def i32(x):
    return ((x + 2147483648) % 4294967296) - 2147483648


@njit(cache=True)
def dotnet_keys(seed, out, n, raw_first):
    SA = np.zeros(56, dtype=np.int64)
    sub = MBIG if seed == -2147483648 else abs(seed)
    mj = i32(MSEED - sub)
    SA[55] = mj
    mk = 1
    for i in range(1, 55):
        ii = (21 * i) % 55
        SA[ii] = mk
        mk = i32(mj - mk)
        if mk < 0: mk += MBIG
        mj = SA[ii]
    for k in range(1, 5):
        for i in range(1, 56):
            v = i32(SA[i] - SA[1 + (i + 30) % 55])
            if v < 0: v += MBIG
            SA[i] = v
    inext = 0; inextp = 21
    for t in range(n):
        inext += 1
        if inext >= 56: inext = 1
        inextp += 1
        if inextp >= 56: inextp = 1
        rv = i32(SA[inext] - SA[inextp])
        if rv == MBIG: rv -= 1
        if rv < 0: rv += MBIG
        SA[inext] = rv
        if t == 0: raw_first[0] = rv
        out[t] = int((rv * (1.0 / MBIG)) * 29)


@njit(parallel=True, cache=True)
def sweep(gen, lo, hi, c, T, thr, hits_seed, hits_var, hits_score, counter):
    nseg = 64
    per = (hi - lo + nseg - 1) // nseg
    for g in prange(nseg):
        K = np.zeros(H, dtype=np.int64); P = np.zeros(H, dtype=np.int64); rf = np.zeros(1, dtype=np.int64)
        a = lo + g * per; b = min(hi, a + per)
        for sd in range(a, b):
            seed = sd
            if gen == 0:
                if seed >= 2147483648: seed -= 4294967296
                java_keys(seed, K, H)
            elif gen == 2:
                java_keys(seed, K, H)
            else:
                dotnet_keys(seed, K, H, rf)
            for vv in range(6 * c.shape[0]):
                var = vv % 6; sidx = vv // 6
                mode = var // 2; atb = var % 2
                tot = 0.0
                for i in range(H):
                    x = c[sidx, i]; k = K[i]
                    if mode == 0: y = (x - k) % 29
                    elif mode == 1: y = (x + k) % 29
                    else: y = (k - x) % 29
                    P[i] = 28 - y if atb == 1 else y
                for i in range(H - 2):
                    tot += T[P[i] * 841 + P[i + 1] * 29 + P[i + 2]]
                sc = tot / (H - 2)
                if sc > thr:
                    j = counter[g]
                    if j < hits_seed.shape[1]:
                        hits_seed[g, j] = seed; hits_var[g, j] = vv; hits_score[g, j] = sc
                        counter[g] = j + 1


def selftest():
    ok_java = java_first_int(0) == -1155484576 and java_first_int(42) == -1170105035
    K = np.zeros(1, dtype=np.int64); rf = np.zeros(1, dtype=np.int64)
    dotnet_keys(0, K, 1, rf); a = rf[0]; dotnet_keys(1, K, 1, rf); b = rf[0]
    return ok_java and a == 1559595546 and b == 534011718


if __name__ == "__main__":
    gen = {"java": 0, "dotnet": 1, "javams": 2}[sys.argv[1]]
    total = int(sys.argv[2]) if len(sys.argv) > 2 else (2 ** 32 if gen == 0 else 2 ** 31)
    secs = [int(x) for x in os.environ.get("SECS", "7,8,9,11,12,13,14,15").split(",")]; thr = float(os.environ.get("THR", "-4.0"))
    assert selftest(), "self-test failed"
    print("self-tests passed", flush=True)
    T = table(); S = load_sections(); c = np.array([runes_only(S[q])[:H] for q in secs], dtype=np.int64)
    chunk = 2 ** 26
    allhits = []
    t0 = time.time()
    start = int(os.environ.get("START", "0"))
    for lo in range(start, total, chunk):
        hi = min(total, lo + chunk)
        hs = np.zeros((64, 16384), dtype=np.int64); hv = np.zeros((64, 16384), dtype=np.int64)
        hsc = np.zeros((64, 16384)); cnt = np.zeros(64, dtype=np.int64)
        sweep(gen, lo, hi, c, T, thr, hs, hv, hsc, cnt)
        for g in range(64):
            for j in range(min(cnt[g], 16384)):
                allhits.append((hsc[g, j], int(hs[g, j]), int(hv[g, j])))
        print(f"{hi}/{total} seeds  {time.time()-t0:.0f}s  hits>{thr}: {len(allhits)}", flush=True)
    allhits.sort(reverse=True)
    # verification on 48 runes
    ver = []
    for sc, seed, vv in allhits[:3000]:
        var = vv % 6; sec = secs[vv // 6]; c48 = np.array(runes_only(S[sec])[:48], dtype=np.int64)
        K = np.zeros(48, dtype=np.int64); rf = np.zeros(1, dtype=np.int64)
        (java_keys(seed, K, 48) if gen in (0, 2) else dotnet_keys(seed, K, 48, rf))
        mode, atb = var // 2, var % 2
        y = (c48 - K) % 29 if mode == 0 else (c48 + K) % 29 if mode == 1 else (K - c48) % 29
        P = 28 - y if atb else y
        long = float(T[P[:-2] * 841 + P[1:-1] * 29 + P[2:]].mean())
        ver.append((long, sc, seed, ["sub", "sub/atb", "add", "add/atb", "rev", "rev/atb"][var] + f" sec{sec}", to_latin(P)))
    ver.sort(reverse=True)
    print("TOP after 48-rune verification (English ~ -3.5, random ~ -6.8):")
    for v in ver[:15]:
        print(f"  long={v[0]:.3f} head={v[1]:.3f} seed={v[2]} {v[3]} :: {v[4]}")
