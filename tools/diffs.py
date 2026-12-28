import sys,os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")
from lp import *
from collections import Counter
S=load_sections()
U=[7,8,9,11,12,13,14,15]
allc=[]
for i in U: allc+=runes_only(S[i])
print("unsolved total", len(allc))
for gap in (1,2,3,4,5):
    d=[(allc[j]-allc[j-gap])%29 for j in range(gap,len(allc))]
    s=[(allc[j]+allc[j-gap])%29 for j in range(gap,len(allc))]
    print(f"gap{gap}: diff IoC {ioc(d):.3f} zero-rate {d.count(0)/len(d)*29:.2f}x  sum IoC {ioc(s):.3f}")
d=[(allc[j]-allc[j-1])%29 for j in range(1,len(allc))]
cnt=Counter(d); print("diff histogram:", [cnt[k] for k in range(29)])
cnt=Counter(allc); print("rune histogram:", [cnt[k] for k in range(29)])
# same across word boundaries vs within words?
inw=acr=inw0=acr0=0
for i in U:
    s=S[i]; prev=None; sep=False
    for ch in s:
        if ch in R2I:
            x=R2I[ch]
            if prev is not None:
                if sep: acr+=1; acr0+= x==prev
                else: inw+=1; inw0+= x==prev
            prev=x; sep=False
        elif ch in "-.&§": sep=True
print(f"doublets within words {inw0}/{inw} ({inw0/inw*29:.2f}x), across words {acr0}/{acr} ({acr0/acr*29:.2f}x)")
