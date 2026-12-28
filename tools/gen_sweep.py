"""Unified PRNG seed sweep. Generators:
  java (int seeds), javams (raw long seeds), dotnet, py3 (random.seed(int)+randint(0,28)),
  numpy (legacy RandomState.randint(0,29)), go (math/rand Go1.x Seed+Intn(29)), ruby (srand(n)+rand(29)).
Starts: STARTS=sections (8 LP2 section starts) or pages (every unsolved LP2 page start).
Env: GEN, LO, HI, STARTS, THR."""
import os, sys, re, time
import numpy as np
from numba import njit, prange
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lp import load_sections, runes_only, to_latin, R2I, DATA
from prng_numba import table, java_keys, dotnet_keys
from py3_mt_sweep import base_state, out_k, seeded, keys as py3_keys, keys_np, N

H = 24
GO_M = 2147483647
GO_A = 48271


def go_cooked():
    src = open(os.path.join(os.path.dirname(__file__), "..", "go_src", "rng.go"), encoding="utf-8").read()
    body = src.split("rng_cooked", 1)[1].split("{", 1)[1].split("}", 1)[0]
    vals = [int(x) for x in re.findall(r"-?\d+", body)]
    assert len(vals) == 607, len(vals)
    return np.array(vals, dtype=np.int64)


def go_powers():
    P = np.zeros(20 + 3 * 607 + 4, dtype=np.int64); p = 1
    for s in range(P.shape[0]):
        P[s] = p; p = (p * GO_A) % GO_M
    return P


GO_COOKED = go_cooked()
GO_POW = go_powers()


@njit(cache=True)
def go_vec(seed, i, COOK, POW):
    s1 = 20 + 3 * i + 1
    x1 = (seed * POW[s1]) % 2147483647
    x2 = (seed * POW[s1 + 1]) % 2147483647
    x3 = (seed * POW[s1 + 2]) % 2147483647
    u = (x1 << 40) ^ (x2 << 20) ^ x3 ^ COOK[i]
    return u & 9223372036854775807


@njit(cache=True)
def go_add(a, b):
    # (a + b) mod 2^63 for 0 <= a, b < 2^63, without signed overflow
    lim = 9223372036854775807
    if a > lim - b:
        return a - (lim - b) - 1
    return a + b


@njit(cache=True)
def go_keys(seed, K, n, COOK, POW):
    s = seed % 2147483647
    if s < 0: s += 2147483647
    if s == 0: s = 89482311
    mx = 2147483647 - (2147483648 % n_mod())
    k = 0; got = 0
    while got < n and k < 260:
        x = go_add(go_vec(s, 333 - k, COOK, POW), go_vec(s, 606 - k, COOK, POW))
        k += 1
        v = x >> 32
        if v > mx: continue
        K[got] = v % 29; got += 1


@njit(cache=True)
def n_mod():
    return 29


@njit(cache=True)
def ruby_keys(seed, base, mt, K):
    # Ruby srand(n): init_by_array with 32-bit words of n (one word for n < 2^32); rand(29) = genrand & 31, retry if > 28
    seeded(seed, base, mt)
    k = 0; n = 0
    while n < K.shape[0] and k < 226:
        r = out_k(mt, k) & 31; k += 1
        if r <= 28:
            K[n] = r; n += 1


@njit(cache=True)
def py27_keys(seed, base, mt, K):
    """Python 2.7 random.seed(int) (same init_by_array as Py3) + randint(0,28) == int(random()*29),
    random() = (a*67108864 + b) / 2**53 with a = out>>5, b = out>>6 (two outputs per key)."""
    seeded(seed, base, mt)
    k = 0; n = 0
    while n < K.shape[0] and k < 225:
        a = out_k(mt, k) >> 5; b = out_k(mt, k + 1) >> 6; k += 2
        K[n] = int(((a * 67108864.0 + b) * (1.0 / 9007199254740992.0)) * 29.0); n += 1
    return n


@njit(cache=True)
def gen_keys(gid, seed, K, base, mt, rf, COOK, POW):
    if gid == 0:
        s = seed - 4294967296 if seed >= 2147483648 else seed
        java_keys(s, K, K.shape[0])
    elif gid == 1:
        dotnet_keys(seed, K, K.shape[0], rf)
    elif gid == 2:
        java_keys(seed, K, K.shape[0])
    elif gid == 3:
        py3_keys(seed, base, mt, K)
    elif gid == 4:
        keys_np(seed, base, mt, K)
    elif gid == 5:
        go_keys(seed, K, K.shape[0], COOK, POW)
    elif gid == 7:
        py27_keys(seed, base, mt, K)
    else:
        ruby_keys(seed, base, mt, K)


@njit(parallel=True, cache=True)
def sweep(gid, lo, hi, c, T, thr, hs, hv, hsc, cnt, base, COOK, POW):
    nseg = 64
    per = (hi - lo + nseg - 1) // nseg
    for g in prange(nseg):
        mt = np.zeros(624, dtype=np.int64); K = np.zeros(24, dtype=np.int64); P = np.zeros(24, dtype=np.int64)
        rf = np.zeros(1, dtype=np.int64)
        a = lo + g * per; b = min(hi, a + per)
        for seed in range(a, b):
            gen_keys(gid, seed, K, base, mt, rf, COOK, POW)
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


GIDS = {"java": 0, "dotnet": 1, "javams": 2, "py3": 3, "numpy": 4, "go": 5, "ruby": 6, "py27": 7}


def starts(kind):
    """Return list of (label, rune list from that start onward) for unsolved LP2."""
    if kind == "sections":
        S = load_sections()
        return [(f"sec{q}", runes_only(S[q])) for q in (7, 8, 9, 11, 12, 13, 14, 15)]
    txt = open(os.path.join(DATA, "lp.txt"), encoding="utf-8").read().split("Page     : %", 1)[1]
    pages = txt.split("%")
    stream = []; out = []
    for i, p in enumerate(pages):
        r = [R2I[ch] for ch in p if ch in R2I]
        if 15 <= i <= 70 and len(r) >= 24:
            out.append((f"img{i+2}", len(stream)))
        stream += r
    return [(lab, stream[pos:]) for lab, pos in out]


def selftest():
    K = np.zeros(10, dtype=np.int64)
    go_keys(1, K, 10, GO_COOKED, GO_POW)
    # Go <=1.19 playground: rand.Intn(100) with default Seed(1) -> 81 87 47 59 81 18 25 40 56 0 ; we test the Int31 path via n=100
    return K


@njit(cache=True)
def go_intn_test(seed, n, out, COOK, POW):
    mx = 2147483647 - (2147483648 % n)
    k = 0; got = 0
    while got < out.shape[0]:
        x = go_add(go_vec(seed, 333 - k, COOK, POW), go_vec(seed, 606 - k, COOK, POW))
        k += 1
        v = x >> 32
        if v > mx: continue
        out[got] = v % n; got += 1


if __name__ == "__main__":
    t = np.zeros(10, dtype=np.int64); go_intn_test(1, 100, t, GO_COOKED, GO_POW)
    assert t.tolist() == [81, 87, 47, 59, 81, 18, 25, 40, 56, 0], ("Go self-test failed", t.tolist())
    print("Go self-test passed (Seed(1) Intn(100) = 81 87 47 59 81 18 25 40 56 0)", flush=True)
    gname = os.environ["GEN"]; gid = GIDS[gname]
    lo = int(os.environ.get("LO", "0")); hi = int(os.environ["HI"])
    kind = os.environ.get("STARTS", "sections"); thr = float(os.environ.get("THR", "-4.0"))
    ST = starts(kind)
    c = np.array([r[:24] for _, r in ST], dtype=np.int64)
    T = table(); base = base_state()
    print(f"gen={gname} seeds [{lo},{hi}) starts={kind} ({len(ST)}) thr={thr}", flush=True)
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
    for sc, seed, vv in allhits[:4000]:
        var = vv % 6; lab, runes = ST[vv // 6]; c48 = np.array(runes[:48], dtype=np.int64)
        K = np.zeros(48, dtype=np.int64); gen_keys(gid, seed, K, base, mt, rf, GO_COOKED, GO_POW)
        cm, atb = var // 2, var % 2
        y = (c48 - K) % 29 if cm == 0 else (c48 + K) % 29 if cm == 1 else (K - c48) % 29
        P = 28 - y if atb else y
        ver.append((float(T[P[:-2] * 841 + P[1:-1] * 29 + P[2:]].mean()), sc, seed, ["sub", "sub/atb", "add", "add/atb", "rev", "rev/atb"][var] + " " + lab, to_latin(P)))
    ver.sort(reverse=True)
    print("TOP after 48-rune verification (English ~ -3.5, random ~ -6.8):")
    for v in ver[:12]:
        print(f"  long={v[0]:.3f} head={v[1]:.3f} seed={v[2]} {v[3]} :: {v[4]}")
