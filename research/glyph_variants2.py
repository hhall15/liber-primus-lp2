import numpy as np, collections, sys
sys.stdout.reconfigure(encoding="utf-8")
A = np.load("research/glyph_crops.npy", allow_pickle=True)
by = collections.defaultdict(list)
for lat, img, k, g in A: by[lat].append((img, k, g))
print("class  modal-size  n  XOR-dist to medoid: median p90 max | #outliers(>3x median+20) where")
for lat, v in by.items():
    sz = collections.Counter(g.shape for _, _, g in v).most_common(1)[0][0]
    S = [(i, k, g.astype(np.int16)) for i, k, g in v if g.shape == sz]
    if len(S) < 10: continue
    M = np.stack([g for _, _, g in S]).reshape(len(S), -1)
    D = (M[:, None, :] != M[None, :, :]).sum(-1)
    med = D.sum(1).argmin(); d = D[med]
    thr = 3 * np.median(d) + 20
    out = [(S[j][0], S[j][1], int(d[j])) for j in np.nonzero(d > thr)[0]]
    print(f"{lat:>3} {sz} {len(S):3d}  {np.median(d):5.0f} {np.percentile(d,90):5.0f} {d.max():5d} | {len(out)} {out[:6]}")
