import sys,os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re, glob
from collections import Counter
from lp import *
D=os.path.join(HERE,"..")
def translit(word):
    w=word.upper().replace("QU","CW").replace("Q","C").replace("K","C").replace("V","U").replace("Z","S")
    out=[];i=0
    while i<len(w):
        for L in (3,2,1):
            t=w[i:i+L]
            if L==3 and t=="ING": out.append(21); i+=3; break
            if L==2 and t in ("TH","EO","NG","OE","AE","IA","IO","EA"):
                out.append({"IO":27}.get(t, LAT.index(t) if t in LAT else 27)); i+=2; break
            if L==1 and t in LAT: out.append(LAT.index(t)); i+=1; break
        else: i+=1
    return out
text=""
for f in glob.glob(os.path.join(D,"corpus","*.txt")):
    t=open(f,encoding="utf-8",errors="ignore").read()
    t=t.split("*** START",1)[-1].split("*** END",1)[0]; text+=t+" "
words=re.findall(r"[A-Za-z]+",text)
seq=[]; wc=Counter()
for w in words:
    r=translit(w); seq+=r; wc[w.upper()]+=1
c3=Counter(tuple(seq[i:i+3]) for i in range(len(seq)-2))
with open(os.path.join(DATA,"rune_ngrams.txt"),"w",encoding="utf-8") as f:
    for k,v in c3.items(): f.write(",".join(map(str,k))+" "+str(v)+"\n")
c1=Counter(seq)
with open(os.path.join(DATA,"rune_unigrams.txt"),"w") as f:
    for i in range(29): f.write(f"{i} {c1[i]}\n")
with open(os.path.join(DATA,"words.txt"),"w") as f:
    for w,n in wc.most_common(20000): f.write(w+"\n")
print(len(seq), "runes;", ioc(seq), "ioc;", len(c3),"trigrams")
