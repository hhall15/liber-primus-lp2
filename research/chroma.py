import os, numpy as np
from PIL import Image
D = r"archive/iddqd/iddqd-master/liber-primus__images--full"
for n in range(17, 75):
    im = Image.open(os.path.join(D, f"{n:02d}.jpg"))
    if im.mode != "RGB": continue
    a = np.asarray(im).astype(np.int16)
    c = np.maximum(np.abs(a[...,0]-a[...,1]), np.abs(a[...,1]-a[...,2]))
    big = c > 40
    ys, xs = np.nonzero(big)
    box = (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else None
    print(n, "maxchroma", int(c.max()), "px>40:", int(big.sum()), "bbox", box, "mean", round(float(a.mean()),1))
