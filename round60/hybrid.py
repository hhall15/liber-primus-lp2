"""Hybrid reader: for glyphs the vision reader put in a confusable family, pick the class by binary-mask IoU against
templates harvested from OTHER LP2 pages (never p13-18). Validation on p14-15 (canon open)."""
import sys, os, difflib, numpy as np
sys.path.insert(0, r"C:/path/to/cicada\tools"); sys.stdout.reconfigure(encoding="utf-8")
from PIL import Image; import glyphs as G
from lp import DATA, R2I, LAT
FAM = [set("ᛞᛗᛖ"), set("ᚦᚹ"), set("ᚠᚩᚪᚫ")]
txt = open(os.path.join(DATA, "lp.txt"), encoding="utf-8").read().split("Page     : %", 1)[1]; pages = txt.split("%")
IMG = r"C:/path/to/cicada\archive\iddqd\iddqd-master\liber-primus__images--full"
H, Wn = 96, 48
def norm(crop):
    a = np.asarray(crop.convert("L")) < 128; ys, xs = np.nonzero(a)
    if len(ys) == 0: return np.zeros((H, Wn), bool)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((Wn, H))) > 127
tmpl = {}
for img in range(40, 73):
    if 30 <= img <= 35: continue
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
            if any(r in f for f in FAM): tmpl.setdefault(r, []).append(norm(im.crop((x0, y0, x1, y1))))
print("templates:", {LAT[R2I[r]]: len(v) for r, v in tmpl.items()})
def iou(a, b): return (a & b).sum() / max(1, (a | b).sum())
def decide(mask, fam):
    sc = {r: np.mean(sorted([iou(mask, t) for t in tmpl[r]])[-5:]) for r in fam if r in tmpl}
    return max(sc, key=sc.get), sc
def page_boxes(book, xl, xr):
    im = Image.open(f"relikd/p{book}.jpg").convert("L"); a = np.asarray(im) < 128; W = a.shape[1]
    t = np.zeros_like(a); t[:, int(W * xl):int(W * xr)] = a[:, int(W * xl):int(W * xr)]
    return im, [(y0, y1, [b for b in G.boxes(t[y0:y1]) if b[2] == "glyph"]) for y0, y1 in G.lines_of(t)]
if __name__ == "__main__":
    # validation: every canon glyph in a confusable family on p14 (lines 1-7, boxes == runes per line) -> hybrid decision vs canon
    for book, xl, xr in ((14, .24, .99),):
        canon_lines = [[c for c in l if c in R2I] for l in pages[book + 15].split("/")]; canon_lines = [l for l in canon_lines if l]
        im, lines = page_boxes(book, xl, xr); ok = tot = 0; errs = []
        for (y0, y1, bx), cl in zip(lines, canon_lines):
            if len(bx) != len(cl): continue
            for (x0, x1, _), r in zip(bx, cl):
                f = next((f for f in FAM if r in f), None)
                if not f: continue
                d, sc = decide(norm(im.crop((x0, y0, x1, y1))), f); tot += 1; ok += d == r
                if d != r: errs.append(f"{LAT[R2I[r]]}->{LAT[R2I[d]]}")
        print(f"p{book} hybrid on confusable glyphs: {ok}/{tot} correct; errors {errs}")
