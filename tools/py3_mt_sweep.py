"""Python 3 random.seed(n) + randint(0,28)/randrange(29)/choice(29-list) keystreams for all n in [0, 2^32).
(Python 3 _randbelow = getrandbits(5) with rejection; listed NOT covered in Dukotah's ledger: 'library wrappers'.)"""
import os, sys, time, random
import numpy as np
from numba import njit, prange
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lp import load_sections, runes_only, to_latin
from prng_numba import table

H = 24
N = 624; M = 397
MASK = 0xFFFFFFFF


def base_state():
    mt = np.zeros(N, dtype=np.int64)
    mt[0] = 19650218
    for i in range(1, N):
        mt[i] = (1812433253 * (mt[i - 1] ^ (mt[i - 1] >> 30)) + i) & MASK
    return mt


@njit(cache=True)
def seeded(seed, base, mt):
    for i in range(N): mt[i] = base[i]
    i = 1; j = 0
    for _ in range(N):  # k = max(N, keylen) = 624
        mt[i] = ((mt[i] ^ (((mt[i - 1] ^ (mt[i - 1] >> 30)) * 1664525) & 0xFFFFFFFF)) + seed + j) & 0xFFFFFFFF
        i += 1; j += 1
        if i >= N:
            mt[0] = mt[N - 1]; i = 1
        if j >= 1: j = 0
    for _ in range(N - 1):
        mt[i] = ((mt[i] ^ (((mt[i - 1] ^ (mt[i - 1] >> 30)) * 1566083941) & 0xFFFFFFFF)) - i) & 0xFFFFFFFF
        i += 1
        if i >= N:
            mt[0] = mt[N - 1]; i = 1
    mt[0] = 0x80000000


@njit(cache=True)
def out_k(mt, k):
    # k-th output of the first twist (k < 227 uses untwisted mt[k+397])
    y = (mt[k] & 0x80000000) | (mt[k + 1] & 0x7FFFFFFF)
    v = mt[k + M] ^ (y >> 1)
    if y & 1: v ^= 0x9908B0DF
    v ^= (v >> 11)
    v ^= (v << 7) & 0x9D2C5680
    v ^= (v << 15) & 0xEFC60000
    v ^= (v >> 18)
    return v & 0xFFFFFFFF


@njit(cache=True)
def keys(seed, base, mt, K):
    seeded(seed, base, mt)
    k = 0; n = 0
    while n < K.shape[0] and k < 226:
        r = out_k(mt, k) >> 27; k += 1
        if r < 29:
            K[n] = r; n += 1
    return n


@njit(cache=True)
def keys_np(seed, base, mt, K):
    # numpy legacy RandomState: init_genrand(seed); randint(0,29) = (genrand & 31) with rejection
    mt[0] = seed & 0xFFFFFFFF
    for i in range(1, 460):
        mt[i] = (1812433253 * (mt[i - 1] ^ (mt[i - 1] >> 30)) + i) & 0xFFFFFFFF
    k = 0; n = 0
    while n < K.shape[0] and k < 60:
        r = out_k(mt, k) & 31; k += 1
        if r < 29:
            K[n] = r; n += 1
    return n


MODE = 1 if os.environ.get("MODE", "py3") == "numpy" else 0


@njit(parallel=True, cache=True)
def sweep(lo, hi, base, c, T, thr, hs, hv, hsc, cnt, gmode):
    nseg = 64
    per = (hi - lo + nseg - 1) // nseg
    for g in prange(nseg):
        mt = np.zeros(N, dtype=np.int64); K = np.zeros(H, dtype=np.int64); P = np.zeros(H, dtype=np.int64)
        a = lo + g * per; b = min(hi, a + per)
        for seed in range(a, b):
            if gmode == 1:
                keys_np(seed, base, mt, K)
            else:
                keys(seed, base, mt, K)
            for vv in range(6 * c.shape[0]):
                var = vv % 6; sidx = vv // 6; mode = var // 2; atb = var % 2
                for i in range(H):
                    x = c[sidx, i]; kk = K[i]
                    if mode == 0: y = (x - kk) % 29
                    elif mode == 1: y = (x + kk) % 29
                    else: y = (kk - x) % 29
                    P[i] = 28 - y if atb == 1 else y
                tot = 0.0
                for i in range(H - 2):
                    tot += T[P[i] * 841 + P[i + 1] * 29 + P[i + 2]]
                sc = tot / (H - 2)
                if sc > thr:
                    j = cnt[g]
                    if j < hs.shape[1]:
                        hs[g, j] = seed; hv[g, j] = vv; hsc[g, j] = sc; cnt[g] = j + 1


def selftest(base):
    mt = np.zeros(N, dtype=np.int64); K = np.zeros(40, dtype=np.int64)
    for s in (0, 1, 42, 3301, 123456789, 4294967295):
        random.seed(s); ref = [random.randint(0, 28) for _ in range(40)]
        random.seed(s); ref2 = [random.choice(range(29)) for _ in range(40)]
        keys(s, base, mt, K)
        if K.tolist() != ref or ref != ref2:
            return False
    return True


if __name__ == "__main__":
    total = int(sys.argv[1]) if len(sys.argv) > 1 else 2 ** 32
    base = base_state()
    if MODE == 1:
        mt = np.zeros(N, dtype=np.int64); K = np.zeros(40, dtype=np.int64)
        for sd in (0, 1, 42, 3301, 123456789, 4294967295):
            rs = np.random.RandomState(sd); ref = rs.randint(0, 29, size=40).tolist()
            keys_np(sd, base, mt, K); assert K.tolist() == ref, ("numpy self-test failed", sd)
        print("self-test vs numpy RandomState.randint passed", flush=True)
    else:
        assert selftest(base), "self-test vs CPython random failed"
    print("self-test vs CPython random.randint/choice passed", flush=True)
    secs = [int(x) for x in os.environ.get("SECS", "7,8,9,11,12,13,14,15").split(",")]; thr = float(os.environ.get("THR", "-4.0"))
    T = table(); S = load_sections(); c = np.array([runes_only(S[q])[:H] for q in secs], dtype=np.int64)
    chunk = 2 ** 25; allhits = []; t0 = time.time()
    for lo in range(0, total, chunk):
        hi = min(total, lo + chunk)
        hs = np.zeros((64, 16384), dtype=np.int64); hv = np.zeros((64, 16384), dtype=np.int64); hsc = np.zeros((64, 16384)); cnt = np.zeros(64, dtype=np.int64)
        sweep(lo, hi, base, c, T, thr, hs, hv, hsc, cnt, MODE)
        for g in range(64):
            for j in range(min(cnt[g], 16384)):
                allhits.append((hsc[g, j], int(hs[g, j]), int(hv[g, j])))
        print(f"{hi}/{total} seeds  {time.time()-t0:.0f}s  hits>{thr}: {len(allhits)}", flush=True)
    allhits.sort(reverse=True)
    ver = []; mt = np.zeros(N, dtype=np.int64)
    for sc, seed, vv in allhits[:3000]:
        var = vv % 6; sec = secs[vv // 6]; c48 = np.array(runes_only(S[sec])[:48], dtype=np.int64)
        K = np.zeros(48, dtype=np.int64); (keys_np if MODE == 1 else keys)(seed, base, mt, K)
        mode, atb = var // 2, var % 2
        y = (c48 - K) % 29 if mode == 0 else (c48 + K) % 29 if mode == 1 else (K - c48) % 29
        P = 28 - y if atb else y
        ver.append((float(T[P[:-2] * 841 + P[1:-1] * 29 + P[2:]].mean()), sc, seed, ["sub", "sub/atb", "add", "add/atb", "rev", "rev/atb"][var] + f" sec{sec}", to_latin(P)))
    ver.sort(reverse=True)
    print("TOP after 48-rune verification (English ~ -3.5, random ~ -6.8):")
    for v in ver[:15]:
        print(f"  long={v[0]:.3f} head={v[1]:.3f} seed={v[2]} {v[3]} :: {v[4]}")
