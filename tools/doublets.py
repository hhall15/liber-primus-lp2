import sys,os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")
from lp import *
from collections import Counter
S=load_sections(); U=[7,8,9,11,12,13,14,15]
cat=Counter(); tot=Counter(); runes=Counter(); poss=[]
for sec in U:
    prev=None; seps=set(); k=0
    for ch in S[sec]:
        if ch in R2I:
            x=R2I[ch]
            if prev is not None:
                kind = "page" if "%" in seps else "line" if "/" in seps else "word" if seps&set("-.&§") else "inword"
                tot[kind]+=1
                if x==prev: cat[kind]+=1; runes[LAT[x]]+=1; poss.append((sec,k))
            prev=x; seps=set(); k+=1
        elif ch in "%/-.&§": seps.add(ch)
for kind in tot: print(f"{kind:7}: {cat[kind]:3}/{tot[kind]:5} = {cat[kind]/tot[kind]*29:.2f}x expected")
print("doubled runes:", runes.most_common())
gaps=[b[1]-a[1] for a,b in zip(poss,poss[1:]) if a[0]==b[0]]
print("gaps between doublets (sorted):", sorted(gaps)[:30])
