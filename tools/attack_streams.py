import sys,os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")
from lp import *
from itertools import islice, count
from decimal import Decimal, getcontext
S=load_sections(); U=[7,8,9,11,12,13,14,15]
L=150
def digits_of(name,n=3000):
    getcontext().prec=n+10
    import math
    if name=="pi":
        # Machin
        def arctan(x):
            x=Decimal(1)/x; s=t=x; x2=x*x; k=1; sign=-1
            while True:
                t*=x2; term=t/(2*k+1)
                if term==0: break
                s+=sign*term; sign=-sign; k+=1
            return s
        v=16*arctan(5)-4*arctan(239)
    elif name=="e": v=Decimal(1).exp()
    elif name=="phi": v=(1+Decimal(5).sqrt())/2
    elif name=="sqrt2": v=Decimal(2).sqrt()
    return [int(ch) for ch in str(v).replace(".","")[:n]]
P=list(islice(prime_gen(),20000))
fib=[0,1]
while len(fib)<20000: fib.append((fib[-1]+fib[-2])%29)
fams={
 "primes":P, "totient":[p-1 for p in P], "primes+1":[p+1 for p in P],
 "fib":fib, "squares":[i*i for i in range(20000)], "tri":[i*(i+1)//2 for i in range(20000)],
 "nat":list(range(20000)), "primeidx_mod":[P[i]%29 for i in range(20000)],
 "phi(n)":[sum(1 for k in range(1,n+1) if math.gcd(k,n)==1) if n<3000 else 0 for n in range(1,3001)],
}
import math
for d in ("pi","e","phi","sqrt2"): fams[d]=digits_of(d)
fams["gp_vals"]=[PRIMES[i%29] for i in range(20000)]
res=[]
for sec in U:
    c=runes_only(S[sec])[:L]
    for name,ks in fams.items():
        for off in list(range(0,60))+[sum(len(runes_only(S[j])) for j in range(sec))]:
            ks2=ks[off:off+L+60]
            if len(ks2)<L+60: continue
            for mode in ("sub","add","rev"):
                for atb in (False,True):
                    for sk in (False,True):
                        try: p=stream(c,ks2,skip_f=sk,mode=mode,atb=atb)
                        except StopIteration: continue
                        res.append((ngram_score(p),sec,name,off,mode,atb,sk,p))
# also: plain shift + atbash for each section
for sec in U:
    c=runes_only(S[sec])[:L]
    for k in range(29):
        for atb in (False,True):
            p=shift(c,k); p=atbash(p) if atb else p
            res.append((ngram_score(p),sec,"caesar",k,"",atb,False,p))
res.sort(key=lambda r:-r[0])
print("candidates tested:",len(res))
for r in res[:15]: print(f"{r[0]:.3f} sec{r[1]} {r[2]} off={r[3]} {r[4]} atb={r[5]} skipF={r[6]} :: {to_latin(r[7][:40])}")
