import numpy as np, collections, sys
sys.stdout.reconfigure(encoding="utf-8")
A = np.load("research/glyph_crops.npy", allow_pickle=True)
by = collections.defaultdict(list)
for lat, img, k, g in A: by[lat].append((img, k, g))
page = collections.defaultdict(lambda: [0, 0])   # img -> [variant, total]
mixed = collections.Counter()
for lat, v in by.items():
    sz = collections.Counter(g.shape for _, _, g in v).most_common(1)[0][0]
    S = [(i, k, g) for i, k, g in v if g.shape == sz]
    if len(S) < 10: continue
    M = np.stack([g for _, _, g in S]).reshape(len(S), -1)
    D = (M[:, None, :] != M[None, :, :]).sum(-1); d = D[D.sum(1).argmin()]
    var = d > 3 * np.median(d) + 20
    per = collections.defaultdict(set)
    for (i, k, g), f in zip(S, var):
        page[i][0] += f; page[i][1] += 1; per[i].add(bool(f))
    for i, s in per.items():
        if len(s) == 2: mixed[i] += 1
gray = set([33,34,35,36,37,38,41,42,45,46,47,48,58,59,60,61,62,63,64,65,67,68,69]); rgb0 = set([21,22,26,27,28,29,30,51,52])
for i in sorted(page):
    v, t = page[i]; tag = "GRAY" if i in gray else ("RGB-nochroma" if i in rgb0 else "RGB-red")
    print(f"img {i:2d} {tag:13s} variant {v:3d}/{t:3d} = {v/t:4.0%}  classes mixed within page: {mixed[i]}")
