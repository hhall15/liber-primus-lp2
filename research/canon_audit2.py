"""Unsupervised: leader-cluster all LP2 glyph crops by padded XOR shape (glyphs repeat within 1-px rasterisation jitter).
Cluster label = majority canon label. Line-level check: a line whose glyphs mostly agree with their cluster labels is
correctly paired; isolated disagreements inside such lines are candidate transcription errors."""
import numpy as np, collections, sys
sys.stdout.reconfigure(encoding="utf-8")
A = np.load("research/glyph_crops.npy", allow_pickle=True)
H, W = 118, 92
def pad(g):
    z = np.zeros((H, W), bool); h, w = min(H, g.shape[0]), min(W, g.shape[1]); z[:h, :w] = g[:h, :w]; return z
lab = [a[0] for a in A]; img = [int(a[1]) for a in A]; line = [int(a[2]) for a in A]
P = np.stack([pad(a[3]) for a in A]).reshape(len(A), -1); wid = [a[3].shape[1] for a in A]
reps, members = [], []
cid = np.zeros(len(A), int)
for i in range(len(A)):
    best, bj = 10**9, -1
    for j, r in enumerate(reps):
        if abs(wid[r] - wid[i]) > 2: continue
        d = (P[r] != P[i]).sum()
        if d < best: best, bj = d, j
    if best <= 300: cid[i] = bj; members[bj].append(i)
    else: cid[i] = len(reps); reps.append(i); members.append([i])
clab = [collections.Counter(lab[m] for m in ms).most_common(1)[0][0] for ms in members]
purity = [collections.Counter(lab[m] for m in ms).most_common(1)[0][1] / len(ms) for ms in members]
big = [j for j in range(len(reps)) if len(members[j]) >= 5]
print(f"{len(A)} glyphs -> {len(reps)} shape clusters ({len(big)} with >=5 members). Clusters per class:",
      dict(collections.Counter(clab[j] for j in big)))
lines = collections.defaultdict(list)
for i in range(len(A)): lines[(img[i], line[i])].append(i)
good = bad = 0; cands = []
for key, ix in sorted(lines.items()):
    agree = np.mean([clab[cid[i]] == lab[i] for i in ix])
    if agree >= 0.85:
        good += 1
        for pos, i in enumerate(ix):
            if clab[cid[i]] != lab[i]:
                cands.append((key[0], key[1] + 1, pos + 1, lab[i], clab[cid[i]], len(members[cid[i]]), round(purity[cid[i]], 2)))
    else: bad += 1
print(f"lines correctly paired with canon (>=85% agree): {good}; mis-paired lines excluded: {bad}")
print("CANDIDATE canon disagreements inside well-paired lines: (img, line, pos, canon, shape-cluster label, cluster size, purity)")
for c in cands: print(" ", c)
