import numpy as np, sys
sys.argv = ["x", "400"]
from djubei_ttp import score, D, PEN
from skip_classic import build_streams
_, lp = build_streams(); lp = np.array(lp)
rng = np.random.default_rng(5)
def enc(P, K):
    out = []; t = 0
    for p in P:
        y = (p + K[t]) % 29
        if out and y == out[-1] and rng.random() < .81: t += 1; y = (p + K[t]) % 29
        out.append(y); t += 1
    return out
sc = []
for trial in range(40):
    K = rng.integers(0, 29, 2000)
    o1, o2 = rng.integers(0, len(lp) - 500, 2)
    c1 = enc(lp[o1:o1 + 420][::-1], K)[::-1]; c2 = enc(lp[o2:o2 + 420][::-1], K)[::-1]   # same key running backward from both anchors
    cc = np.array(c1 + list(rng.integers(0, 29, 3000)) + c2, dtype=np.int64)
    sc.append(score(cc, len(c1), len(cc), 400, D, PEN))
sc = np.array(sc); z = (sc - 26.99) / 3.28
print(f"planted two-time pads: mean score {sc.mean():.2f} (null 27.0 ± 3.3) | mean z {z.mean():+.1f} | detected at z>3: {np.mean(z>3):.0%}")
