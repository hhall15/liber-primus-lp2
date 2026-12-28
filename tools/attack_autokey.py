import sys,os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")
import numpy as np, itertools
from lp import *
S=load_sections(); U=[7,8,9,11,12,13,14,15]
q=load_quads(); T=np.full((29,29,29), q["_floor"])
for k,v in q.items():
    if k!="_floor": T[k]=v
allc=[]; [allc.extend(runes_only(S[i])) for i in U]; a=np.array(allc)
# ciphertext autokey at any gap: diff stream must be English -> IoC
worst=max((ioc(list((a[g:]-a[:-g])%29)),g) for g in range(1,301))
print("ciphertext-autokey max diff-IoC over gaps 1..300:", worst)
worst=max((ioc(list((a[g:]+a[:-g])%29)),g) for g in range(1,301))
print("ciphertext-autokey max sum-IoC over gaps 1..300:", worst)
PV=np.array(PRIMES)
W=40; best=[]
for sec in U:
    c=np.array(runes_only(S[sec])[:W])
    for k in (1,2,3):
        prim=np.array(list(itertools.product(range(29),repeat=k)))  # (m,k)
        m=len(prim)
        for fn in ("idx","prime"):
            for mode in ("sub","add","rev"):
                for atb in (False,True):
                    P=np.zeros((m,W),dtype=np.int64)
                    full=np.concatenate([prim,P],1)
                    for i in range(W):
                        kv=full[:,i] if fn=="idx" else PV[full[:,i]]
                        x=c[i]
                        y=(x-kv)%29 if mode=="sub" else (x+kv)%29 if mode=="add" else (kv-x)%29
                        full[:,i+k]=28-y if atb else y
                    PP=full[:,k:]
                    s=T[PP[:,:-2],PP[:,1:-1],PP[:,2:]].mean(1); j=int(s.argmax())
                    best.append((float(s[j]),sec,k,fn,mode,atb,PP[j]))
best.sort(key=lambda r:-r[0])
for r in best[:8]: print(f"{r[0]:.3f} sec{r[1]} primerlen={r[2]} {r[3]} {r[4]} atb={r[5]} :: {to_latin(r[6])}")
