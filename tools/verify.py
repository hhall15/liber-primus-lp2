import sys,os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sys; sys.stdout.reconfigure(encoding="utf-8")
from lp import *
S = load_sections()
print("segments:", len(S), [len(runes_only(s)) for s in S])
def word(w): 
    # latin key word -> indices (greedy digraphs)
    out=[];i=0
    while i<len(w):
        for L in (3,2,1):
            t=w[i:i+L].upper()
            if t in LAT: out.append(LAT.index(t)); i+=L; break
        else: raise ValueError(w[i:])
    return out
tests = {
 0: lambda c: atbash(c),
 1: lambda c: vigenere(c, [23,10,1,10,9,10,16,26]),
 3: lambda c: shift(atbash(c), -3) ,
 5: lambda c: vigenere(c, [0,10,4,0,1,19,0,18,4,18,9,0,18]),
 16: lambda c: stream(c, totient_primes()),
}
for i,f in tests.items():
    c = runes_only(S[i]); p = f(c)
    print(i, render(S[i], p)[:160])
for i in (2,4,6,17):
    print(i, render(S[i], runes_only(S[i]))[:120])
