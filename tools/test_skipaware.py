"""Plant test: encrypt real English (solved LP text) with a NumPy-seeded key under the anti-doublet key-skip rule,
then compare rigid vs skip-aware head scores for the true key, and the null distribution for random keys."""
import sys,os; sys.path.insert(0,'.')
import numpy as np, random
from lp import load_sections, runes_only, atbash, shift, to_latin
from prng_numba import table
from skipaware import skip_score, skip_decode, enc, dec
T=table(); S=load_sections()
plain=atbash(runes_only(S[0]))+runes_only(S[2])+shift(atbash(runes_only(S[3])),-3)+runes_only(S[4])+runes_only(S[6])+runes_only(S[17])
def encrypt(p,K,cm=0,keep=0.19):
    c=[];t=0
    for i,y in enumerate(p):
        x=enc(y,K[t],cm)
        if i>0 and x==c[-1] and random.random()>keep:
            t+=1; x=enc(y,K[t],cm)
        c.append(x); t+=1
    return c
stk=[np.zeros(64,dtype=np.int64) for _ in range(2)]+[np.zeros(64)]+[np.zeros(64,dtype=np.int64) for _ in range(2)]
rig=[];sk=[];nul=[];skips=[]
for trial in range(400):
    off=random.randrange(0,len(plain)-200); p=plain[off:off+120]
    K=np.random.randint(0,29,size=400)
    c=np.array(encrypt(p,K))
    # count skips in first 24
    P=(c[:24]-K[:24])%29
    rig.append(T[P[:-2]*841+P[1:-1]*29+P[2:]].mean())
    sk.append(skip_score(c[:24],K,0,0,T,*stk))
    Kr=np.random.randint(0,29,size=40); nul.append(skip_score(c[:24],Kr,0,0,T,*stk))
rig=np.array(rig);sk=np.array(sk);nul=np.array(nul)
print(f"true key, rigid:      median {np.median(rig):.2f}, fraction > -4.0: {np.mean(rig>-4.0):.2f}")
print(f"true key, skip-aware: median {np.median(sk):.2f}, fraction > -4.0: {np.mean(sk>-4.0):.2f}")
print(f"random key, skip-aware: median {np.median(nul):.2f}, 99.9th pct {np.quantile(nul,0.999):.2f}")
# full decode check
p=plain[100:300]; K=np.random.randint(0,29,size=600); c=np.array(encrypt(p,K))
d=skip_decode(c,K,0,0,T,len(c)); print("skip_decode accuracy on 200 runes:", np.mean(d==np.array(p)))
