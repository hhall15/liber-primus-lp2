"""Drift-tolerant two-time-pad test around a repeated cipher anchor.
If positions a and b share the key (skips shift the alignment slowly), then going backward from both anchors the
ciphertexts coincide at ~P(p1=p2) ~ 0.066 instead of 1/29 = 0.0345. Viterbi over drift d in [-D,D], step +-1 with penalty.
Score = best path sum of (eq - 1/29). Null: random anchor pairs with the same spacing constraints."""
import sys, numpy as np
from numba import njit
sys.path.insert(0, ".")
from lp import load_sections, runes_only
S = load_sections(); c = np.array(sum((runes_only(S[q]) for q in (7,8,9,11,12,13,14,15)), []), dtype=np.int64)
D = 12; PEN = 0.5; L = int(sys.argv[1]) if len(sys.argv) > 1 else 400

@njit(cache=True)
def score(c, a, b, L, D, PEN):
    NEG = -1e9; dp = np.full(2 * D + 1, NEG); dp[D] = 0.0; nd = np.empty(2 * D + 1)
    for x in range(1, L + 1):
        for k in range(2 * D + 1):
            best = dp[k]
            if k > 0 and dp[k - 1] - PEN > best: best = dp[k - 1] - PEN
            if k < 2 * D and dp[k + 1] - PEN > best: best = dp[k + 1] - PEN
            i = a - x; j = b - x - (k - D)
            if i < 0 or j < 0 or j >= c.shape[0]: nd[k] = best; continue
            nd[k] = best + ((1.0 if c[i] == c[j] else 0.0) - 1.0 / 29)
        for k in range(2 * D + 1): dp[k] = nd[k]
    m = NEG
    for k in range(2 * D + 1):
        if dp[k] > m: m = dp[k]
    return m

def run(a, b, label):
    s = score(c, a, b, L, D, PEN)
    rng = np.random.default_rng(1); null = []
    while len(null) < 2000:
        x = int(rng.integers(L + D, len(c) - 6)); y = int(rng.integers(L + D, len(c) - 6))
        if abs(x - y) > L + 2 * D: null.append(score(c, x, y, L, D, PEN))
    null = np.array(null); p = (np.sum(null >= s) + 1) / (len(null) + 1)
    print(f"{label}: score {s:.2f} | null mean {null.mean():.2f} sd {null.std():.2f} | z {(s-null.mean())/null.std():+.2f} | p {p:.4f}")

if __name__ == "__main__":
  run(6546, 12941, f"DJUBEI pair, {L} runes back")
  run(5439, 11992, f"BMRNM pair, {L} runes back")
