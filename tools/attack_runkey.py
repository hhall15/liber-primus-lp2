import sys,os,re,glob; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")
import numpy as np
from lp import *
from build_lm import translit  # rebuilds LM on import; cheap enough
S=load_sections(); U=[7,8,9,11,12,13,14,15]
q=load_quads(); T=np.full((29,29,29), q["_floor"])
for k,v in q.items():
    if k!="_floor": T[k]=v
def score_rows(P):  # P: (m,L) int array
    return T[P[:,:-2],P[:,1:-1],P[:,2:]].mean(1)
W=60
keys={}
for f in glob.glob(os.path.join(HERE,"..","corpus","*.txt")):
    t=open(f,encoding="utf-8",errors="ignore").read().split("*** START",1)[-1].split("*** END",1)[0]
    seq=[]; [seq.extend(translit(w)) for w in re.findall(r"[A-Za-z]+",t)]
    keys[os.path.basename(f)]=np.array(seq,dtype=np.int64)
# LP solved plaintext as key, plus the raw ciphertext of every section (incl. solved) as key
lp_plain=[]
for i,f in [(0,atbash),(2,lambda c:c),(3,lambda c:shift(atbash(c),-3)),(4,lambda c:c),(6,lambda c:c),(17,lambda c:c)]:
    lp_plain+=f(runes_only(S[i]))
keys["LP_plain"]=np.array(lp_plain*3)
allc=[]; [allc.extend(runes_only(s)) for s in S]; keys["LP_cipher"]=np.array(allc)
best=[]
for sec in U:
    c=np.array(runes_only(S[sec])[:W])
    for kn,ks in keys.items():
        n=len(ks)-W
        idx=np.arange(n)[:,None]+np.arange(W)[None,:]
        K=ks[idx]
        for mode in ("sub","add","rev"):
            P=(c-K)%29 if mode=="sub" else (c+K)%29 if mode=="add" else (K-c)%29
            for atb in (False,True):
                PP=28-P if atb else P
                s=score_rows(PP); j=int(s.argmax())
                best.append((float(s[j]),sec,kn,j,mode,atb,PP[j]))
                # also reversed key text
best.sort(key=lambda r:-r[0])
for r in best[:12]: print(f"{r[0]:.3f} sec{r[1]} key={r[2]} off={r[3]} {r[4]} atb={r[5]} :: {to_latin(r[6][:40])}")
