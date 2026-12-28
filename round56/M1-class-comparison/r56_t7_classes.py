"""Dukotah Round 56 / C32, lane M1: which <=3-parameter model class explains T7 (doublet-gap clustering)?

Data: the 0/1 doublet indicator d[i] = (x[i] == x[i+1]) over LP2's unsolved stream (86 ones in 12,946 slots).
Each class gives a per-slot doublet probability process; we compute the exact likelihood by a forward pass and
the MARGINAL likelihood by averaging over a fixed prior grid (Occam penalty built in, no tuning on the data).

Classes (free parameters in brackets):
  C0  constant rate                                   [r]
  S2  two-state alternating sessions (Markov switch)  [r_lo, r_hi, switch prob]
  PR  partial reset: rate falls to r_lo for a run started at word-start-like random points, recovers geometrically
      -> modelled as a 2-state chain with asymmetric switching                [r, r_lo, enter, leave] -> fixed leave grid
  TR  drift / fatigue: log-rate linear in position                            [r0, slope]
Plant check: simulate from each class (params drawn from its prior, conditioned to 70-110 doublets), and see whether
the highest marginal likelihood recovers the generating class (target >= 0.80, per the round's Aiming Test Q1).
"""
import sys, numpy as np
from numba import njit
sys.path.insert(0, r"C:\Users\Hayde\cicada\tools")

N_SLOTS = 12946
R_GRID = np.exp(np.linspace(np.log(0.002), np.log(0.02), 24))      # per-slot doublet rate prior (log-uniform)
SW_GRID = np.exp(np.linspace(np.log(1e-4), np.log(1e-2), 16))      # switch probability per slot (mean run 100..10000)
SLOPE_GRID = np.linspace(-1.5, 1.5, 25)                            # log-rate change across the whole book


@njit(cache=True)
def ll_hmm2(d, r0, r1, a01, a10):
    """Log-likelihood of 0/1 sequence d under a 2-state Markov-modulated Bernoulli (stationary start)."""
    pi0 = a10 / (a01 + a10); f0 = pi0; f1 = 1 - pi0; ll = 0.0
    for i in range(d.shape[0]):
        if i > 0:
            g0 = f0 * (1 - a01) + f1 * a10; g1 = f0 * a01 + f1 * (1 - a10); f0 = g0; f1 = g1
        if d[i]: f0 *= r0; f1 *= r1
        else: f0 *= 1 - r0; f1 *= 1 - r1
        s = f0 + f1; ll += np.log(s); f0 /= s; f1 /= s
    return ll


@njit(cache=True)
def ll_trend(d, r0, slope):
    n = d.shape[0]; ll = 0.0
    for i in range(n):
        r = r0 * np.exp(slope * (i / n - 0.5))
        if r > 0.5: r = 0.5
        ll += np.log(r) if d[i] else np.log(1 - r)
    return ll


def logmeanexp(v):
    v = np.asarray(v); m = v.max(); return m + np.log(np.mean(np.exp(v - m)))


def marginals(d):
    d = d.astype(np.int64); k = d.sum(); n = len(d)
    c0 = logmeanexp([k * np.log(r) + (n - k) * np.log(1 - r) for r in R_GRID])
    s2 = []                                                         # symmetric sessions: one switch rate
    for i, a in enumerate(R_GRID):
        for b in R_GRID[i + 1:]:
            for sw in SW_GRID: s2.append(ll_hmm2(d, a, b, sw, sw))
    pr = []                                                         # partial reset: rare entry into a quiet state
    for r in R_GRID:
        for frac in (0.0, 0.1, 0.25):                               # quiet-state rate as a fraction of r
            for enter in SW_GRID[::3]:
                for leave in SW_GRID[::3]:
                    if leave > enter: pr.append(ll_hmm2(d, r, r * frac + 1e-6, enter, leave))
    tr = [ll_trend(d, r, s) for r in R_GRID for s in SLOPE_GRID]
    return {"C0": c0, "S2": logmeanexp(s2), "PR": logmeanexp(pr), "TR": logmeanexp(tr)}


def simulate(cls, rng):
    while True:
        n = N_SLOTS
        if cls == "C0":
            r = rng.choice(R_GRID); d = rng.random(n) < r
        elif cls in ("S2", "PR"):
            if cls == "S2":
                a, b = np.sort(rng.choice(R_GRID, 2, replace=False)); sw = rng.choice(SW_GRID); a01 = a10 = sw; r0, r1 = a, b
            else:
                r = rng.choice(R_GRID); frac = rng.choice([0.0, 0.1, 0.25]); e, l = np.sort(rng.choice(SW_GRID[::3], 2, replace=False))
                r0, r1, a01, a10 = r, r * frac + 1e-6, e, l
            s = 0 if rng.random() < a10 / (a01 + a10) else 1; d = np.zeros(n, bool)
            for i in range(n):
                if i and rng.random() < (a01 if s == 0 else a10): s ^= 1
                d[i] = rng.random() < (r0 if s == 0 else r1)
        else:
            r = rng.choice(R_GRID); sl = rng.choice(SLOPE_GRID)
            d = rng.random(n) < np.minimum(0.5, r * np.exp(sl * (np.arange(n) / n - 0.5)))
        if 70 <= d.sum() <= 110: return d


def t7(d):
    p = np.flatnonzero(d); g = np.diff(p).astype(float)
    return float(np.corrcoef(g[:-1], g[1:])[0, 1]) if len(g) > 2 else 0.0


if __name__ == "__main__":
    from lp import load_sections, runes_only
    S = load_sections(); x = np.array(sum((runes_only(S[q]) for q in (7, 8, 9, 11, 12, 13, 14, 15)), []))
    d = x[1:] == x[:-1]
    m = marginals(d); best = max(m, key=m.get)
    print(f"REAL: doublets {d.sum()}  T7 {t7(d):.3f}")
    for k, v in sorted(m.items(), key=lambda kv: -kv[1]): print(f"   {k}: log marginal {v:9.2f}   vs C0 {v - m['C0']:+6.2f} nats")
    if len(sys.argv) > 1 and sys.argv[1] == "plants":
        reps = int(sys.argv[2]) if len(sys.argv) > 2 else 40
        rng = np.random.default_rng(56); conf = {}
        for cls in ("C0", "S2", "PR", "TR"):
            got = []
            for _ in range(reps):
                mm = marginals(simulate(cls, rng)); got.append(max(mm, key=mm.get))
            conf[cls] = {c: got.count(c) / reps for c in ("C0", "S2", "PR", "TR")}
            print(f"PLANT {cls}: recovered as " + "  ".join(f"{c} {conf[cls][c]:.2f}" for c in conf[cls]), flush=True)


@njit(cache=True)
def sim_hmm(n, r0, r1, a01, a10, u):
    d = np.zeros(n, np.bool_); s = 0 if u[0] < a10 / (a01 + a10) else 1
    for i in range(n):
        if i and u[2 * i + 1] < (a01 if s == 0 else a10): s ^= 1
        d[i] = u[2 * i + 2] < (r0 if s == 0 else r1)
    return d


def simulate_t7(cls, rng, lo=0.380, hi=0.46, max_tries=200000):
    """Plants that look like LP2: 70-110 doublets AND T7 in [lo, hi] (C5b's band). Returns (d, tries)."""
    for t in range(1, max_tries + 1):
        n = N_SLOTS
        if cls == "TR":
            d = rng.random(n) < np.minimum(0.5, rng.choice(R_GRID) * np.exp(rng.choice(SLOPE_GRID) * (np.arange(n) / n - 0.5)))
        elif cls == "C0":
            d = rng.random(n) < rng.choice(R_GRID)
        else:
            if cls == "S2":
                a, b = np.sort(rng.choice(R_GRID, 2, replace=False)); sw = rng.choice(SW_GRID); args = (a, b, sw, sw)
            else:
                r = rng.choice(R_GRID); frac = rng.choice([0.0, 0.1, 0.25]); e, l = np.sort(rng.choice(SW_GRID[::3], 2, replace=False))
                args = (r, r * frac + 1e-6, e, l)
            d = sim_hmm(n, *args, rng.random(2 * n + 2))
        k = d.sum()
        if 70 <= k <= 110 and lo <= t7(d) <= hi: return d, t
    return None, max_tries


def plants_t7(reps, seed=5656):
    rng = np.random.default_rng(seed)
    for cls in ("S2", "PR", "TR", "C0"):
        got = []; tries = []
        for _ in range(reps):
            d, t = simulate_t7(cls, rng); tries.append(t)
            if d is None: break
            mm = marginals(d); got.append((max(mm, key=mm.get), max(v for k, v in mm.items() if k != "C0") - mm["C0"]))
        if not got: print(f"PLANT|T7 {cls}: no admitted plant in {tries[-1]} tries"); continue
        n = len(got); win = {c: sum(g[0] == c for g in got) / n for c in ("C0", "S2", "PR", "TR")}
        print(f"PLANT|T7 {cls} (n={n}, admit 1/{np.mean(tries):.0f}): best = " + "  ".join(f"{c} {win[c]:.2f}" for c in win)
              + f" | beats C0 by >=3 nats: {np.mean([g[1] >= 3 for g in got]):.2f} | P(score <= real -0.05): {np.mean([g[1] <= -0.05 for g in got]):.3f}", flush=True)


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "plants_t7":
    plants_t7(int(sys.argv[2]) if len(sys.argv) > 2 else 30, int(sys.argv[3]) if len(sys.argv) > 3 else 5656)
