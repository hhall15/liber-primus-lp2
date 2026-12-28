"""Find every red mark in LP pages 0-74, extract dot-grid bit matrices."""
import os, numpy as np
from PIL import Image
from scipy import ndimage as nd
D = r"archive/iddqd/iddqd-master/liber-primus__images--full"
out = []
for n in range(0, 75):
    try: im = Image.open(os.path.join(D, f"{n:02d}.jpg"))
    except PermissionError: print(n, "LOCKED"); continue
    if im.mode != "RGB": continue
    a = np.asarray(im).astype(np.int16)
    red = (a[...,0] > 120) & (a[...,1] < 80) & (a[...,2] < 80)
    lab, k = nd.label(nd.binary_dilation(red, iterations=6))
    for sl in nd.find_objects(lab):
        h, w = sl[0].stop-sl[0].start, sl[1].stop-sl[1].start
        if h > 140 or w > 80 or red[sl].sum() < 200: continue   # small marks only
        sub = red[sl]; dl, nd_ = nd.label(sub)
        cs = np.array(nd.center_of_mass(sub, dl, range(1, nd_+1)))
        out.append((n, sl[1].start, sl[0].start, w, h, nd_, cs))
for n, x, y, w, h, k, cs in out:
    ys = np.round((cs[:,0]-cs[:,0].min())/14).astype(int); xs = np.round((cs[:,1]-cs[:,1].min())/14).astype(int)
    G = np.zeros((ys.max()+1, xs.max()+1), int); G[ys, xs] = 1
    print(f"page {n} at ({x},{y}) {w}x{h} dots={k}  rows:", " ".join("".join(map(str, r)) for r in G))

# robust: compare centroid sets to the first mark with the same dot count (tolerance 3 px)
from collections import defaultdict
ref = {}; groups = defaultdict(list)
for n, x, y, w, h, k, cs in out:
    if k < 8: continue
    c = cs - cs.min(0)
    key = None
    for kk, r in ref.items():
        if len(r) == len(c):
            d = np.sqrt(((c[:,None,:]-r[None,:,:])**2).sum(-1)).min(1).max()
            if d < 3: key = kk; break
    if key is None: key = f"T{len(ref)}"; ref[key] = c
    groups[key].append(f"p{n}@{x},{y}")
print("\nDISTINCT DOT-GRID SHAPES (3px tolerance):")
for kk, v in groups.items(): print(kk, len(ref[kk]), "dots", len(v), "x:", " ".join(v))
