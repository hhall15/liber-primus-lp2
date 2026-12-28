import numpy as np, collections, sys
from PIL import Image
A = np.load("research/glyph_crops.npy", allow_pickle=True)
by = collections.defaultdict(list)
for lat, img, k, g in A: by[lat].append((img, k, g))
tiles = []
for lat in ["M", "E", "Y", "U", "O", "R"]:
    v = by[lat]; sz = collections.Counter(g.shape for *_, g in v).most_common(1)[0][0]
    S = [g for *_, g in v if g.shape == sz]; M = np.stack(S).reshape(len(S), -1)
    D = (M[:, None, :] != M[None, :, :]).sum(-1); med = D.sum(1).argmin(); d = D[med]
    var = np.nonzero(d > 3 * np.median(d) + 20)[0]
    base, alt = S[med], S[var[0]]
    rgb = np.ones(base.shape + (3,), np.uint8) * 255
    rgb[base & alt] = (0, 0, 0); rgb[base & ~alt] = (0, 120, 255); rgb[~base & alt] = (230, 0, 0)
    tiles.append(Image.fromarray(rgb).resize((base.shape[1] * 4, base.shape[0] * 4), Image.NEAREST))
    cols = np.nonzero((base != alt).any(0))[0]; rows = np.nonzero((base != alt).any(1))[0]
    print(lat, "differs in columns", cols.tolist(), "rows", rows.min(), "-", rows.max(), " pixels", int((base != alt).sum()))
W = Image.new("RGB", (sum(t.width + 20 for t in tiles), max(t.height for t in tiles)), "white"); x = 0
for t in tiles: W.paste(t, (x, 0)); x += t.width + 20
W.save("research/glyph_variant_diff.png")
