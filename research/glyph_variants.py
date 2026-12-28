"""Do copies of the same rune differ? Harvest raw binary crops per canon class over LP2 page images (iddqd 17-72),
pages where line/box counts match the canon. Report size & ink stats, then cluster by aligned XOR distance."""
import sys, os, numpy as np, collections
sys.path.insert(0, "tools"); sys.path.insert(0, "round60"); sys.stdout.reconfigure(encoding="utf-8")
from PIL import Image; import glyphs as G
from lp import DATA, R2I, LAT
txt = open(os.path.join(DATA, "lp.txt"), encoding="utf-8").read().split("Page     : %", 1)[1]; pages = txt.split("%")
IMG = "archive/iddqd/iddqd-master/liber-primus__images--full"
crops = collections.defaultdict(list)
for img in range(17, 73):
    try: im = Image.open(os.path.join(IMG, "%02d.jpg" % img)).convert("L")
    except PermissionError: continue
    cl = [[c for c in l if c in R2I] for l in pages[img - 2].split("/")]; cl = [l for l in cl if l]
    a = np.asarray(im) < 128; t = np.zeros_like(a); t[:, :int(a.shape[1] * .82)] = a[:, :int(a.shape[1] * .82)]
    L = G.lines_of(t); gl = [[b for b in G.boxes(t[y0:y1]) if b[2] == "glyph"] for y0, y1 in L]
    if len(L) != len(cl): continue
    for k in range(len(cl)):
        if len(gl[k]) != len(cl[k]): continue
        y0, y1 = L[k]
        for (x0, x1, _), r in zip(gl[k], cl[k]):
            g = a[y0:y1, x0:x1]; ys, xs = np.nonzero(g)
            g = g[ys.min():ys.max()+1, xs.min():xs.max()+1]
            crops[r].append((img, k, g))
np.save("research/glyph_crops.npy", np.array([(LAT[R2I[r]], i, k, g) for r, v in crops.items() for i, k, g in v], dtype=object), allow_pickle=True)
for r, v in sorted(crops.items(), key=lambda kv: R2I[kv[0]]):
    sz = collections.Counter((g.shape[1], g.shape[0]) for _, _, g in v)
    ink = np.array([g.sum() for _, _, g in v])
    print(f"{LAT[R2I[r]]:>3} n={len(v):4d} sizes(top4)={sz.most_common(4)} ink mean={ink.mean():.0f} sd={ink.std():.1f} min={ink.min()} max={ink.max()}")
