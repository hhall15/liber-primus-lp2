"""Decisive test: are rune shape-variants a rendering artifact of fractional glyph position (bilevel rasterisation)?
1) Words = glyph runs between separator dots. Fit gap(c_i -> c_{i+1}) = d[c_i] + e[c_{i+1}] by least squares on integer
   left-edge gaps (mean of floor differences = true real advance).
2) Per word, find the fractional offset phi consistent with all integer left edges, giving each glyph's phase frac(q_i).
3) Ask whether phase predicts the shape variant (per class threshold window), using cross-validation by page halves."""
import sys, os, numpy as np, collections
sys.path.insert(0, "tools"); sys.path.insert(0, "round60"); sys.stdout.reconfigure(encoding="utf-8")
from PIL import Image; import glyphs as G
from lp import DATA, R2I, LAT
txt = open(os.path.join(DATA, "lp.txt"), encoding="utf-8").read().split("Page     : %", 1)[1]; pages = txt.split("%")
IMG = "archive/iddqd/iddqd-master/liber-primus__images--full"
words = []   # list of [(img, class, x0, bitmap)]
for img in range(17, 73):
    try: im = Image.open(os.path.join(IMG, "%02d.jpg" % img)).convert("L")
    except PermissionError: continue
    a = np.asarray(im) < 128
    cl = [[c for c in l if c in R2I] for l in pages[img - 2].split("/")]; cl = [l for l in cl if l]
    t = np.zeros_like(a); t[:, :int(a.shape[1] * .82)] = a[:, :int(a.shape[1] * .82)]
    L = G.lines_of(t)
    if len(L) != len(cl): continue
    for k, (y0, y1) in enumerate(L):
        bx = G.boxes(t[y0:y1])
        if sum(b[2] == "glyph" for b in bx) != len(cl[k]): continue
        it = iter(cl[k]); cur = []
        for x0, x1, ty in bx:
            if ty == "dot":
                if len(cur) >= 2: words.append((img, k, cur))
                cur = []; continue
            g = a[y0:y1, x0:x1]; ys = np.flatnonzero(g.any(1)); g = g[ys[0]:ys[-1] + 1]
            cur.append((img, LAT[R2I[next(it)]], x0, g))
        if len(cur) >= 2: words.append((img, k, cur))
lines = sorted({(i, k) for i, k, _ in words}); lix = {l: j for j, l in enumerate(lines)}
cls = sorted({c for _, _, w in words for _, c, _, _ in w}); ix = {c: i for i, c in enumerate(cls)}; K = len(cls)
rows, y = [], []
NL = len(lines)
for li, lk, w in words:
    for (i1, c1, x1, _), (i2, c2, x2, _) in zip(w, w[1:]):
        r = np.zeros(2 * K + NL); r[ix[c1]] = 1; r[K + ix[c2]] = 1; r[2 * K + lix[(li, lk)]] = 1; rows.append(r); y.append(x2 - x1)
X = np.array(rows); y = np.array(y, float)
coef, *_ = np.linalg.lstsq(X, y, rcond=None); res = y - X @ coef
print(f"lines {NL}; words {len(words)}, glyph pairs {len(y)}; gap residual sd {res.std():.3f} px (pure rounding noise would be ~0.41)")
# per-word phase
recs = []
grid = np.linspace(0, 1, 400, endpoint=False)
for li, lk, w in words:
    tr_ = coef[2 * K + lix[(li, lk)]]
    C = np.concatenate([[0], np.cumsum([coef[ix[a[1]]] + coef[K + ix[b[1]]] + tr_ for a, b in zip(w, w[1:])])])
    x0s = np.array([g[2] for g in w])
    if np.any(np.abs(np.diff(x0s) - np.diff(C)) > 2.5): continue      # drop words containing a mis-segmented box
    sc = np.array([(np.abs(np.floor(x0s[0] + phi + C) - x0s) == 0).sum() for phi in grid])
    if sc.max() < len(x0s) - 1 or len(x0s) < 3: continue
    ok = grid[sc == sc.max()]
    # circular mean of feasible phi
    ang = np.angle(np.exp(2j*np.pi*ok).mean()) / (2*np.pi) % 1
    width = len(ok) / len(grid)
    for (img, c, x0, g), Ci in zip(w, C):
        recs.append((img, c, (x0s[0] + ang + Ci) % 1, width, g))
print(f"glyphs with a consistent phase: {len(recs)}  (median feasible-phase width {np.median([r[3] for r in recs]):.2f})")
by = collections.defaultdict(list)
for r in recs: by[r[1]].append(r)
tot_ok = tot_n = tot_base = 0
for c, v in sorted(by.items()):
    sz = collections.Counter(g.shape for *_, g in v).most_common(1)[0][0]
    S = [r for r in v if r[4].shape == sz]
    if len(S) < 20: continue
    M = np.stack([r[4] for r in S]).reshape(len(S), -1).astype(np.int8)
    D = (M[:, None, :] != M[None, :, :]).sum(-1); d = D[D.sum(1).argmin()]
    var = d > 3 * np.median(d) + 20
    if var.sum() < 5: continue
    ph = np.array([r[2] for r in S]); pg = np.array([r[0] for r in S])
    def fit(m):
        best = (0, 0, 0)
        for cc in np.linspace(0, 1, 50, endpoint=False):
            for ww in np.linspace(.05, .95, 19):
                acc = ((((ph[m] - cc) % 1) < ww) == var[m]).mean()
                if acc > best[0]: best = (acc, cc, ww)
        return best
    tr = pg % 2 == 0; te = ~tr
    if tr.sum() < 8 or te.sum() < 8: continue
    _, cc, ww = fit(tr)
    acc = ((((ph[te] - cc) % 1) < ww) == var[te]).mean(); base = max(var[te].mean(), 1 - var[te].mean())
    tot_ok += acc * te.sum(); tot_n += te.sum(); tot_base += base * te.sum()
    print(f"{c:>3} n={len(S):3d} variants={var.sum():3d}  held-out accuracy from phase {acc:.2f}  (majority-class {base:.2f})")
print(f"OVERALL held-out: phase {tot_ok/tot_n:.3f} vs majority {tot_base/tot_n:.3f}  over {tot_n} glyphs")

print("\nresidual histogram (rounded px):", sorted(collections.Counter(np.round(res).astype(int)).items()))
# raw gap distributions for the most common class pairs
pairs = collections.defaultdict(list)
for li, lk, w in words:
    for (i1, c1, x1, g1), (i2, c2, x2, _) in zip(w, w[1:]):
        pairs[(c1, c2)].append(x2 - x1 - g1.shape[1])     # white gap between ink boxes
print("white-gap distributions (ink-to-ink px) for the 8 commonest pairs:")
for p, v in sorted(pairs.items(), key=lambda kv: -len(kv[1]))[:8]:
    print(" ", p, len(v), sorted(collections.Counter(v).items()))
allg = [g for v in pairs.values() for g in v]
print("ALL ink-to-ink gaps:", sorted(collections.Counter(allg).items()))
