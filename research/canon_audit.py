"""Whole-LP2 automated transcription audit. Every canon-labelled glyph crop (pages where line/glyph counts match the canon)
is classified by nearest neighbour under padded XOR distance against crops from OTHER pages. Flags canon disagreements."""
import numpy as np, collections, sys
sys.stdout.reconfigure(encoding="utf-8")
A = np.load("research/glyph_crops.npy", allow_pickle=True)
H, W = 118, 92
def pad(g):
    z = np.zeros((H, W), bool); h, w = min(H, g.shape[0]), min(W, g.shape[1]); z[:h, :w] = g[:h, :w]; return z
lab = np.array([a[0] for a in A]); img = np.array([a[1] for a in A]); line = np.array([a[2] for a in A])
P = np.stack([pad(a[3]) for a in A]).reshape(len(A), -1)
wid = np.array([a[3].shape[1] for a in A])
flags = []; correct = 0
for i in range(len(A)):
    m = img != img[i]
    d = (P[m] != P[i]).sum(1) + 40 * np.abs(wid[m] - wid[i])
    L = lab[m]; best = {}
    for c in set(L): best[c] = d[L == c].min()
    pred = min(best, key=best.get); s = sorted(best.values())
    if pred == lab[i]: correct += 1
    else: flags.append((int(img[i]), int(line[i]) + 1, lab[i], pred, int(best[lab[i]]), int(best[pred])))
print(f"glyphs audited {len(A)} on {len(set(img))} pages; nearest-neighbour agrees with canon on {correct} ({correct/len(A):.2%})")
print("disagreements: (iddqd img, line, canon, pixel-NN, dist-to-canon-class, dist-to-NN-class)")
for f in sorted(flags): print(" ", f)
