"""Apply the hybrid within-family decision to a vision TSV (line, box, vision, family). Writes read_p<N>.txt.
Never opens the canon of the page being finalized (hybrid templates come from other pages only)."""
import sys, numpy as np
sys.stdout.reconfigure(encoding="utf-8")
import hybrid as Hy
book, xl, xr = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3])
FAMS = {"DM": set("ᛞᛗᛖ"), "TW": set("ᚦᚹ"), "F": set("ᚠᚩᚪᚫ")}
im, lines = Hy.page_boxes(book, xl, xr)
rows = [l.rstrip("\n").split("\t") for l in open(f"read_p{book}.tsv", encoding="utf-8") if l.strip() and not l.startswith("#")]
out = {}; changed = []
for li, bi, vis, fam in rows:
    li, bi = int(li), int(bi); r = vis
    if fam in FAMS:
        y0, y1, bx = lines[li - 1]; x0, x1, _ = bx[bi - 1]
        d, sc = Hy.decide(Hy.norm(im.crop((x0, y0, x1, y1))), FAMS[fam])
        if d != vis: changed.append(f"L{li}b{bi} {vis}->{d}")
        r = d
    out.setdefault(li, []).append(r)
txt = "\n".join("".join(out[k]) for k in sorted(out)) + "\n"
open(f"read_p{book}.txt", "w", encoding="utf-8").write(txt)
print(txt); print(f"hybrid changed {len(changed)} vision calls:", changed)
