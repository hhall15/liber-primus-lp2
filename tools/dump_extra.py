import sys,os,hashlib
sys.stdout.reconfigure(encoding="utf-8")
D=sys.argv[1]
d=open(os.path.join(D,"05.jpg"),"rb").read()
eoi=d.find(b"\xff\xd9", len(d)-72700-10)
t=d[eoi+2:]
print("05 trailing:",len(t),"bytes; starts:",t[:16].hex(), "| SOI inside?", t[:2]==b"\xff\xd8", "| first EOI at", d.find(b"\xff\xd9"))
open(os.path.join(os.path.dirname(__file__),"..","data","05_trailing.bin"),"wb").write(t)
print(repr(t[:120]))
seen={}
for i in range(17,75):
    d=open(os.path.join(D,f"{i:02d}.jpg"),"rb").read()
    j=2
    while d[j]==0xFF:
        m=d[j+1]; L=int.from_bytes(d[j+2:j+4],"big"); seg=d[j+4:j+2+L]
        if m==0xE2: seen.setdefault(hashlib.md5(seg).hexdigest()[:8],[]).append(i); last=seg
        if m==0xE0 and i in (17,33): print(i,"APP0:",seg.hex())
        if m==0xDA: break
        j+=2+L
print("distinct APP2 blocks:",{k:len(v) for k,v in seen.items()})
print("APP2 len",len(last), repr(last[:200]))
import re
print("strings:",set(re.findall(rb"[ -~]{5,}",last)))
