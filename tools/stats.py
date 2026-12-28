import sys,os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")
from lp import *
S=load_sections()
print("seg  n     IoC   doublets(exp)  ngram   period-IoC best")
for i,s in enumerate(S):
    c=runes_only(s); n=len(c)
    d=sum(c[j]==c[j+1] for j in range(n-1))
    best=max(((sum(ioc(c[o::p]) for o in range(p))/p),p) for p in range(2,30)) if n>100 else (0,0)
    print(f"{i:3} {n:5} {ioc(c):5.2f} {d:5} ({(n-1)/29:5.1f})  {ngram_score(c):6.2f}  {best[0]:.2f}@{best[1]}")
