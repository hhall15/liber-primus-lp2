"""Round 56 / C32, lane M2: t7_prediction_check.py, a check any candidate LP2 key must pass.

A candidate key fixes, at every rune, whether the anti-repeat filter had a CHANCE to fire (a collision: the
encryption would have repeated the previous ciphertext rune) and what it did (skip the key value, or let the
doublet print). The ledger's filter law is 'skip with q ~= 0.81 on a collision'. This checker reads the
candidate's aligned plaintext and key-usage, recomputes every collision, and tests the implied filter against:

  R1 (C0, the M1 pilot winner)  one constant leak rate (1-q) everywhere: binomial fit + homogeneity across the
                                eight sections and across ~1600-rune blocks (chi-square, add-one Monte Carlo p)
  R2 (post-hoc, labelled so)    the partial-reset reading: leak rate inside runes 2739-4379 vs outside

Input: a JSON or TSV with one row per ciphertext rune of the unsolved stream, in order:
    plain   plaintext rune index 0..28
    key     the key value actually applied to produce this rune
    skipped how many key values were skipped (filter fired) before this rune
Op convention: c = (plain + key) mod 29 by default; --op sub for c = (plain - key) mod 29.

Usage:  py t7_prediction_check.py candidate.tsv [--op add|sub]
        py t7_prediction_check.py --self-test
"""
import sys, json, argparse, numpy as np

N = 29
QUIET = (2739, 4379)          # post-hoc partial-reset window (Round 51 lead; M1 pilot quiet stretch)
SECTION_LENS = None           # filled from the ciphertext length if the workbench is available


def load_stream():
    sys.path.insert(0, r"C:\path\to\cicada\tools")
    from lp import load_sections, runes_only
    S = load_sections(); U = (7, 8, 9, 11, 12, 13, 14, 15)
    lens = [len(runes_only(S[q])) for q in U]
    return np.array(sum((runes_only(S[q]) for q in U), [])), lens


def read_candidate(path):
    if path.endswith(".json"):
        rows = json.load(open(path, encoding="utf-8"))
        return (np.array([r["plain"] for r in rows]), np.array([r["key"] for r in rows]), np.array([r["skipped"] for r in rows]))
    a = np.loadtxt(path, dtype=np.int64, comments="#", ndmin=2)
    return a[:, 0], a[:, 1], a[:, 2]


def events(c, plain, key, skipped, keystream=None, op="add"):
    """Per position i>=1: collision = would the UNSKIPPED key value have repeated c[i-1]?
    If skipped[i] > 0, the first-tried key is unknown unless a full keystream is given; we then count the event as
    'filter fired' (a collision by construction of the filter). Returns (coll_pos, leaked) arrays."""
    sign = 1 if op == "add" else -1
    enc = (plain + sign * key) % N
    bad = np.flatnonzero(enc != c)
    if len(bad):
        raise SystemExit(f"FAIL consistency: candidate does not reproduce the ciphertext at {len(bad)} positions (first {bad[:5].tolist()})")
    pos, leak = [], []
    for i in range(1, len(c)):
        if skipped[i] > 0:
            pos.append(i); leak.append(0)                        # filter fired at least once
        elif c[i] == c[i - 1]:
            pos.append(i); leak.append(1)                        # collision let through: a printed doublet
    return np.array(pos), np.array(leak)


def chi2_homog(groups_n, groups_k):
    n = np.asarray(groups_n, float); k = np.asarray(groups_k, float); keep = n > 0
    p = k[keep].sum() / n[keep].sum(); e = n[keep] * p; v = n[keep] * p * (1 - p)
    return float(((k[keep] - e) ** 2 / np.maximum(v, 1e-12)).sum()), p


def mc_p(groups_n, obs, p, reps=20000, seed=56):
    rng = np.random.default_rng(seed); n = np.asarray(groups_n); keep = n > 0; ge = 0
    for _ in range(reps):
        k = rng.binomial(n[keep], p); s, _ = chi2_homog(n[keep], k); ge += s >= obs
    return (ge + 1) / (reps + 1)


def check(c, lens, plain, key, skipped, op="add", quiet=QUIET):
    pos, leak = events(c, plain, key, skipped, op=op)
    out = {"collisions": int(len(pos)), "leaked_doublets": int(leak.sum())}
    if len(pos) < 20:
        out["verdict"] = "FAIL: fewer than 20 filter events; a key this collision-poor cannot reproduce LP2's doublet law"
        return out
    leak_rate = leak.mean(); out["leak_rate"] = round(float(leak_rate), 4)
    lo, hi = 0.10, 0.30                                          # ledger q ~= 0.81 -> leak 0.19; generous band
    out["R1_rate_in_band"] = bool(lo <= leak_rate <= hi)
    edges = np.cumsum([0] + list(lens)); sec = np.searchsorted(edges, pos, side="right") - 1
    gn = [int((sec == s).sum()) for s in range(len(lens))]; gk = [int(leak[sec == s].sum()) for s in range(len(lens))]
    s_obs, p_all = chi2_homog(gn, gk); out["R1_section_homogeneity_p"] = round(mc_p(gn, s_obs, p_all), 4)
    blk = pos // 1600; nb = int(blk.max()) + 1
    bn = [int((blk == b).sum()) for b in range(nb)]; bk = [int(leak[blk == b].sum()) for b in range(nb)]
    b_obs, _ = chi2_homog(bn, bk); out["R1_block_homogeneity_p"] = round(mc_p(bn, b_obs, p_all), 4)
    inq = (pos >= quiet[0]) & (pos <= quiet[1])
    out["R2_posthoc_quiet_leak"] = round(float(leak[inq].mean()), 4) if inq.any() else None
    out["R2_posthoc_outside_leak"] = round(float(leak[~inq].mean()), 4)
    r1 = out["R1_rate_in_band"] and out["R1_section_homogeneity_p"] > 0.01 and out["R1_block_homogeneity_p"] > 0.01
    out["verdict"] = ("PASS R1: implied filter is one constant leak rate in the ledger's band (consistent with the M1 model of record)"
                      if r1 else "FAIL R1: implied filter is not one constant leak rate in [0.10, 0.30]; explain why before claiming a solve")
    return out


def self_test():
    """Plant: real-text plaintext, random key, filter q=0.81 -> must PASS. Same with q=0.40 -> must FAIL on rate.
    Same with the filter switched off in the second half -> must FAIL on homogeneity."""
    rng = np.random.default_rng(3301)
    n = 12947; lens = [729, 1145, 1729, 1894, 1021, 1524, 1589, 3316]
    plain = rng.integers(0, N, n)
    def enc(q_fn):
        K = rng.integers(0, N, 3 * n); c = np.zeros(n, np.int64); key = np.zeros(n, np.int64); sk = np.zeros(n, np.int64); t = 0
        for i in range(n):
            while True:
                y = (plain[i] + K[t]) % N
                if i and y == c[i - 1] and rng.random() < q_fn(i): t += 1; sk[i] += 1; continue
                break
            c[i] = y; key[i] = K[t]; t += 1
        return c, key, sk
    ok = True
    for label, qf, want in (("q=0.81 everywhere", lambda i: 0.81, "PASS"), ("q=0.40 everywhere", lambda i: 0.40, "FAIL"),
                            ("q=0.81 then 0.0 after rune 8000", lambda i: 0.81 if i < 8000 else 0.0, "FAIL")):
        c, key, sk = enc(qf); r = check(c, lens, plain, key, sk)
        got = r["verdict"].split()[0]; ok &= got == want
        print(f"self-test [{label}]: {got} (want {want}) leak={r.get('leak_rate')} sec_p={r.get('R1_section_homogeneity_p')} blk_p={r.get('R1_block_homogeneity_p')}")
    print("SELF-TEST", "OK" if ok else "FAILED"); return ok


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("candidate", nargs="?"); ap.add_argument("--op", default="add", choices=["add", "sub"])
    ap.add_argument("--self-test", action="store_true"); a = ap.parse_args()
    if a.self_test: sys.exit(0 if self_test() else 1)
    c, lens = load_stream(); plain, key, sk = read_candidate(a.candidate)
    if len(plain) != len(c): raise SystemExit(f"FAIL: candidate has {len(plain)} rows, the unsolved stream has {len(c)}")
    print(json.dumps(check(c, lens, plain, key, sk, op=a.op), indent=2))
