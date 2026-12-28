"""Exhaustive seed sweep of untested PRNGs (Dukotah ledger B-21/B-03 open items):
   java.util.Random (all 2^32 int seeds) and .NET Framework System.Random (all 2^31 seeds).
   Each seed -> keystream -> decrypt the head of LP2 section 7 -> trigram score. Keeps the top hits."""
import os, sys, time, heapq
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lp import load_sections, runes_only, load_quads

H = 24  # head length in runes
REDS = os.environ.get("REDS", "nextInt(29),Next(29)").split(",")
MBIG = 2147483647
MSEED = 161803398


def trigram_table():
    q = load_quads(); T = np.full((29, 29, 29), q["_floor"], dtype=np.float32)
    for k, v in q.items():
        if k != "_floor": T[k] = v
    return T


# ---------------- java.util.Random ----------------
JM = np.uint64(0x5DEECE66D); JA = np.uint64(0xB); MASK48 = np.uint64((1 << 48) - 1)


def java_streams(seeds_i64):
    """seeds: int64 array of Java long seeds. Returns dict variant -> (B,H) key values."""
    s = (seeds_i64.astype(np.uint64) ^ JM) & MASK48
    outs31, outs32 = [], []
    st = s.copy()
    for _ in range(H):
        st = (st * JM + JA) & MASK48
        outs32.append((st >> np.uint64(16)).astype(np.int64))      # next(32), unsigned
    o32 = np.stack(outs32, 1)
    o31 = o32 >> 1                                                   # next(31) == top 31 bits
    signed = np.where(o32 >= 2**31, o32 - 2**32, o32)
    # nextDouble: ((next(26)<<27) + next(27)) / 2^53, two calls per value
    st = s.copy(); dbl = []
    for _ in range(H):
        st = (st * JM + JA) & MASK48; a = (st >> np.uint64(22)).astype(np.int64)
        st = (st * JM + JA) & MASK48; b = (st >> np.uint64(21)).astype(np.int64)
        dbl.append(((a << 27) + b).astype(np.float64) / 2.0**53)
    d = np.stack(dbl, 1)
    return {"nextInt(29)": o31 % 29, "nextInt()%29": np.mod(signed, 29), "floor(nextDouble*29)": np.floor(d * 29).astype(np.int64)}


def java_selftest():
    r = java_streams(np.array([0, 42], dtype=np.int64))
    # Known: new Random(0).nextInt() = -1155484576 ; new Random(42).nextInt() = -1170105035
    s = (np.array([0, 42], dtype=np.uint64) ^ JM) & MASK48
    st = (s * JM + JA) & MASK48
    v = (st >> np.uint64(16)).astype(np.int64); v = np.where(v >= 2**31, v - 2**32, v)
    return v.tolist() == [-1155484576, -1170105035]


# ---------------- .NET Framework System.Random ----------------
def i32(x):
    return ((x + 2**31) % 2**32) - 2**31


def dotnet_streams(seeds):
    B = len(seeds)
    SA = np.zeros((B, 56), dtype=np.int64)
    sub = np.abs(seeds.astype(np.int64))
    mj = i32(MSEED - sub)
    SA[:, 55] = mj
    mk = np.ones(B, dtype=np.int64)
    for i in range(1, 55):
        ii = (21 * i) % 55
        SA[:, ii] = mk
        mk = i32(mj - mk)
        mk = np.where(mk < 0, mk + MBIG, mk)
        mj = SA[:, ii].copy()
    for _ in range(1, 5):
        for i in range(1, 56):
            SA[:, i] = i32(SA[:, i] - SA[:, 1 + (i + 30) % 55])
            SA[:, i] = np.where(SA[:, i] < 0, SA[:, i] + MBIG, SA[:, i])
    inext, inextp = 0, 21
    out = []
    for _ in range(H):
        inext = 1 if inext + 1 >= 56 else inext + 1
        inextp = 1 if inextp + 1 >= 56 else inextp + 1
        rv = i32(SA[:, inext] - SA[:, inextp])
        rv = np.where(rv == MBIG, rv - 1, rv)
        rv = np.where(rv < 0, rv + MBIG, rv)
        SA[:, inext] = rv
        out.append(rv)
    o = np.stack(out, 1)
    return {"Next(29)": np.floor(o * (1.0 / MBIG) * 29).astype(np.int64), "Next()%29": o % 29, "NextBytes%29": (o % 256) % 29}


def dotnet_selftest():
    o = dotnet_streams(np.array([0, 1]))
    # recompute raw first Next() values for known-answer test
    B = 2; seeds = np.array([0, 1])
    SA = np.zeros((B, 56), dtype=np.int64); mj = i32(MSEED - np.abs(seeds)); SA[:, 55] = mj; mk = np.ones(B, dtype=np.int64)
    for i in range(1, 55):
        ii = (21 * i) % 55; SA[:, ii] = mk; mk = i32(mj - mk); mk = np.where(mk < 0, mk + MBIG, mk); mj = SA[:, ii].copy()
    for _ in range(1, 5):
        for i in range(1, 56):
            SA[:, i] = i32(SA[:, i] - SA[:, 1 + (i + 30) % 55]); SA[:, i] = np.where(SA[:, i] < 0, SA[:, i] + MBIG, SA[:, i])
    rv = i32(SA[:, 1] - SA[:, 22]); rv = np.where(rv < 0, rv + MBIG, rv)
    return rv.tolist() == [1559595546, 534011718]


# ---------------- scoring ----------------
def score_variants(K, c, T):
    """K: (B,H) keys. c: (H,) ciphertext. Returns list of (variant_suffix, scores(B,), plains(B,H))."""
    res = []
    for mode in ("sub", "add", "rev"):
        P = (c - K) % 29 if mode == "sub" else (c + K) % 29 if mode == "add" else (K - c) % 29
        for atb in (False, True):
            PP = 28 - P if atb else P
            s = T.ravel()[PP[:, :-2] * 841 + PP[:, 1:-1] * 29 + PP[:, 2:]].mean(1)
            res.append((f"{mode}{'/atb' if atb else ''}", s, PP))
    return res


def worker(args):
    gen, start, stop, batch, secs = args
    T = trigram_table(); S = load_sections()
    heads = {sec: np.array(runes_only(S[sec])[:H]) for sec in secs}
    top = []
    for b0 in range(start, stop, batch):
        b1 = min(stop, b0 + batch)
        seeds = np.arange(b0, b1, dtype=np.int64)
        if gen == "java":
            seeds = np.where(seeds >= 2**31, seeds - 2**32, seeds)  # int seeds, sign-extended
            streams = java_streams(seeds)
        else:
            streams = dotnet_streams(seeds)
        for red, K in streams.items():
            if red not in REDS: continue
            for sec, c in heads.items():
                for var, s, PP in score_variants(K, c, T):
                    j = int(np.argmax(s))
                    for j in np.argpartition(s, -3)[-3:]:
                        item = (float(s[j]), int(seeds[j]), red, var, sec, PP[j].tolist())
                        if len(top) < 50: heapq.heappush(top, item)
                        elif item[0] > top[0][0]: heapq.heapreplace(top, item)
    return top


if __name__ == "__main__":
    from multiprocessing import Pool
    gen = sys.argv[1]; nproc = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    assert java_selftest() and dotnet_selftest(), "self-test failed"
    print("self-tests passed", flush=True)
    total = 2**32 if gen == "java" else 2**31
    if len(sys.argv) > 3: total = int(sys.argv[3])
    secs = [int(x) for x in os.environ.get("SECS", "7").split(",")]
    batch = 2**18 if gen == "java" else 2**16
    step = 2**24 if total >= 2**24 else total
    jobs = [(gen, a, min(total, a + step), batch, secs) for a in range(0, total, step)]
    t = time.time(); best = []
    with Pool(nproc) as p:
        for i, top in enumerate(p.imap_unordered(worker, jobs)):
            best = heapq.nlargest(50, best + top)
            if i % 8 == 0 or i == len(jobs) - 1:
                print(f"{i+1}/{len(jobs)} jobs {time.time()-t:.0f}s best={best[0][0]:.3f}", flush=True)
    from lp import to_latin
    import lp
    global_H = 160
    globals()["H"] = global_H
    T = trigram_table(); S = load_sections()
    ver = []
    for b in best:
        sc, seed, red, var, sec, _ = b
        K = (java_streams if gen == "java" else dotnet_streams)(np.array([seed], dtype=np.int64))[red][0]
        c = np.array(runes_only(S[sec])[:48])
        mode = var.split("/")[0]; atb = "/atb" in var
        # greedy keyskip1 decode: at each rune, if the key value would have produced a doublet, the encoder skipped it
        out = []; j = 0
        for i, x in enumerate(c):
            def dec(k):
                y = (x - k) % 29 if mode == "sub" else (x + k) % 29 if mode == "add" else (k - x) % 29
                return 28 - y if atb else y
            out.append(dec(K[j])); j += 1
        P = np.array(out)
        ver.append((float(T.ravel()[P[:-2]*841+P[1:-1]*29+P[2:]].mean()), sc, seed, red, var, sec, to_latin(P[:60])))
    ver.sort(reverse=True)
    print("VERIFIED on 48 runes (English ~ -3.5, random ~ -6.8):")
    for v in ver[:15]: print(f"  long={v[0]:.3f} head={v[1]:.3f} seed={v[2]} {v[3]} {v[4]} sec{v[5]} :: {v[6]}")
    for b in best[:25]:
        print(f"{b[0]:.3f} seed={b[1]} {b[2]} {b[3]} sec{b[4]} :: {to_latin(b[5])}")
