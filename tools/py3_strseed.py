"""Python 3 random.seed(<string>) dictionary attack: seed = int(bytes + sha512(bytes)) -> init_by_array -> randint(0,28).
(Dukotah's ledger only covers Python 2.7 string seeds, which use hash(str) instead.)"""
import os, sys, time, random, hashlib
import numpy as np
from numba import njit, prange
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lp import load_sections, runes_only, to_latin
from prng_numba import table
from py3_mt_sweep import base_state, out_k, N
from og_sweep import keys as candidate_strings

H = 24


def key_words(s: str):
    b = s.encode("utf-8")
    n = int.from_bytes(b + hashlib.sha512(b).digest(), "big")
    w = []
    while n:
        w.append(n & 0xFFFFFFFF); n >>= 32
    return w or [0]


@njit(cache=True)
def seeded_arr(key, klen, base, mt):
    for i in range(N): mt[i] = base[i]
    i = 1; j = 0
    kk = N if N > klen else klen
    for _ in range(kk):
        mt[i] = ((mt[i] ^ (((mt[i - 1] ^ (mt[i - 1] >> 30)) * 1664525) & 0xFFFFFFFF)) + key[j] + j) & 0xFFFFFFFF
        i += 1; j += 1
        if i >= N:
            mt[0] = mt[N - 1]; i = 1
        if j >= klen: j = 0
    for _ in range(N - 1):
        mt[i] = ((mt[i] ^ (((mt[i - 1] ^ (mt[i - 1] >> 30)) * 1566083941) & 0xFFFFFFFF)) - i) & 0xFFFFFFFF
        i += 1
        if i >= N:
            mt[0] = mt[N - 1]; i = 1
    mt[0] = 0x80000000


@njit(cache=True)
def keys_from(key, klen, base, mt, K):
    seeded_arr(key, klen, base, mt)
    k = 0; n = 0
    while n < K.shape[0] and k < 226:
        r = out_k(mt, k) >> 27; k += 1
        if r < 29:
            K[n] = r; n += 1


@njit(parallel=True, cache=True)
def run(KEYS, KLEN, base, c, T, best_s, best_v):
    for idx in prange(KEYS.shape[0]):
        mt = np.zeros(N, dtype=np.int64); K = np.zeros(H, dtype=np.int64); P = np.zeros(H, dtype=np.int64)
        keys_from(KEYS[idx], KLEN[idx], base, mt, K)
        bs = -99.0; bv = 0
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
            if tot / (H - 2) > bs:
                bs = tot / (H - 2); bv = vv
        best_s[idx] = bs; best_v[idx] = bv


if __name__ == "__main__":
    base = base_state()
    mt = np.zeros(N, dtype=np.int64); K = np.zeros(40, dtype=np.int64)
    for s in ("divinity", "3301", "Cicada", "the primes are sacred", "ᛞᛁᚢᛁᚾᛁᛏᚣ"):
        random.seed(s); ref = [random.randint(0, 28) for _ in range(40)]
        w = key_words(s); keys_from(np.array(w + [0] * (64 - len(w)), dtype=np.int64), len(w), base, mt, K)
        assert K.tolist() == ref, ("self-test failed", s)
    print("self-test vs CPython random.seed(str) passed", flush=True)
    strs = [s for s in candidate_strings() if len(s.encode("utf-8")) <= 160]
    print("candidate strings:", len(strs), flush=True)
    W = [key_words(s) for s in strs]
    ML = max(len(w) for w in W)
    KEYS = np.zeros((len(W), ML), dtype=np.int64); KLEN = np.array([len(w) for w in W], dtype=np.int64)
    for i, w in enumerate(W): KEYS[i, :len(w)] = w
    secs = [7, 8, 9, 11, 12, 13, 14, 15]
    T = table(); S = load_sections(); c = np.array([runes_only(S[q])[:H] for q in secs], dtype=np.int64)
    bs = np.zeros(len(W)); bv = np.zeros(len(W), dtype=np.int64)
    t = time.time(); run(KEYS, KLEN, base, c, T, bs, bv); print(f"scored in {time.time()-t:.0f}s", flush=True)
    order = np.argsort(-bs)[:400]
    ver = []
    for i in order:
        var = bv[i] % 6; sec = secs[bv[i] // 6]; c48 = np.array(runes_only(S[sec])[:48], dtype=np.int64)
        K = np.zeros(48, dtype=np.int64); keys_from(KEYS[i], KLEN[i], base, mt, K)
        mode, atb = var // 2, var % 2
        y = (c48 - K) % 29 if mode == 0 else (c48 + K) % 29 if mode == 1 else (K - c48) % 29
        P = 28 - y if atb else y
        ver.append((float(T[P[:-2] * 841 + P[1:-1] * 29 + P[2:]].mean()), float(bs[i]), strs[i], ["sub", "sub/atb", "add", "add/atb", "rev", "rev/atb"][var] + f" sec{sec}", to_latin(P)))
    ver.sort(reverse=True)
    print("TOP after 48-rune verification (English ~ -3.5, random ~ -6.8):")
    for v in ver[:12]:
        print(f"  long={v[0]:.3f} head={v[1]:.3f} seed={ascii(v[2])[:50]} {v[3]} :: {v[4]}")
