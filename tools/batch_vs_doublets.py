import sys,os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, random
from lp import R2I, DATA
txt=open(os.path.join(DATA,"lp.txt"),encoding="utf-8").read().split("Page     : %",1)[1]
pages=txt.split("%")
print("raw pages:",len(pages))
GRAY={33,34,35,36,37,38,41,42,45,46,47,48,58,59,60,61,62,63,64,65,67,68,69}
# continuous rune stream with page labels
stream=[];lab=[]
for i,p in enumerate(pages):
    for ch in p:
        if ch in R2I: stream.append(R2I[ch]); lab.append(i+2)  # transcription page i = image i+2 (LP2)
stream=np.array(stream); lab=np.array(lab)
lp2=lab>=17
unsolved=(lab>=17)&(lab<=72)
pairs=np.where(unsolved[1:]&unsolved[:-1])[0]
d=(stream[pairs+1]==stream[pairs])
g=np.isin(lab[pairs+1],list(GRAY))
def rate(m): return d[m].sum(), m.sum(), d[m].mean()*29
print("grayscale pages: doublets %d / %d pairs = %.2fx expected"%rate(g))
print("color pages:     doublets %d / %d pairs = %.2fx expected"%rate(~g))
obs=d[g].mean()-d[~g].mean()
# permutation test over pages (keep page blocks intact)
pg=lab[pairs+1]; up=np.unique(pg); ng=len(set(up)&GRAY); null=[]
for _ in range(20000):
    gs=set(np.random.choice(up,ng,replace=False)); m=np.isin(pg,list(gs)); null.append(d[m].mean()-d[~m].mean())
null=np.array(null); print("difference %.5f, two-sided permutation p = %.3f"%(obs, np.mean(np.abs(null)>=abs(obs))))
per=[(p,int(d[pg==p].sum()),int((pg==p).sum())) for p in up]
print("per page (image#, doublets, pairs, G=gray):"," ".join(f"{p}{'G' if p in GRAY else ''}:{a}/{b}" for p,a,b in per))
