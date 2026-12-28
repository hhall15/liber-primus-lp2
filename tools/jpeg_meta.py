import sys,os,hashlib,math
from collections import Counter
D=sys.argv[1]; O=sys.argv[2]
def ent(b):
    c=Counter(b); n=len(b); return -sum(v/n*math.log2(v/n) for v in c.values()) if n else 0
print("img  size     segs                          trailing  qhash    lp_outguessed==full?")
for i in range(75):
    p=os.path.join(D,f"{i:02d}.jpg"); d=open(p,"rb").read()
    same = open(os.path.join(O,f"{i:02d}.jpg"),"rb").read()==d
    j=2; segs=[]; qt=b""
    while j<len(d) and d[j]==0xFF:
        m=d[j+1]
        if m==0xD9: break
        L=int.from_bytes(d[j+2:j+4],"big"); seg=d[j+4:j+2+L]
        if m==0xDB: qt+=seg
        if m==0xFE: segs.append("COM:"+seg[:40].decode("latin1"))
        else: segs.append(f"{m:02X}")
        if m==0xDA: break
        j+=2+L
    eoi=d.rfind(b"\xff\xd9"); trail=len(d)-eoi-2
    print(f"{i:02d} {len(d):8} {' '.join(segs)[:30]:30} {trail:8}  {hashlib.md5(qt).hexdigest()[:8]} {same}")
# 58152-byte outputs: shared-prefix analysis
fs=[f for f in sorted(os.listdir(O)) if f.endswith(".txt") and os.path.getsize(os.path.join(O,f))==58152]
bs={f:open(os.path.join(O,f),"rb").read() for f in fs}
print("58152-byte outputs:",fs)
for f in fs:
    b=bs[f]; print(f, "entropy %.3f"%ent(b), "first bytes", b[:8].hex())
import itertools
for a,b in itertools.combinations(fs,2):
    x,y=bs[a],bs[b]; eq=sum(1 for u,v in zip(x,y) if u==v)
    if eq>1000: print(f"  {a} vs {b}: {eq} equal byte positions ({eq/58152:.1%})")
