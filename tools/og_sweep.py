import os,sys,re,time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
from outguess_py import *
I="C:/path/to/cicada/archive/iddqd/iddqd-master/"
MAGIC=[b"-----BEGIN",b"\xff\xd8\xff",b"PK\x03\x04",b"%PDF",b"\x89PNG",b"\x1f\x8b",b"GIF8",b"BZh",b"7z\xbc\xaf",b"\x85\x01",b"\x84\x8c",b"\x99\x01",b"\xa3\x01",b"ID3"]
def keys():
    K=set()
    tr=open(I+"liber-primus__translation/liber-primus__translation.txt",encoding="utf-8").read()
    for line in tr.splitlines():
        s=re.sub(r"^[\d.\s+]+","",line).strip()
        if s: K|={s,s.lower(),s.title(),s.replace(" ",""),s.replace(" ","").lower(),s.replace("  "," ")}
        for w in re.findall(r"[A-Za-z]+",line): K|={w,w.lower(),w.title()}
    lp=open(I+"liber-primus__transcription--master/liber-primus__transcription--master.txt",encoding="utf-8").read()
    for w in re.findall(r"[\u16a0-\u16ff]+",lp): K.add(w)
    for dp,_,fs in os.walk(I):
        for f in fs:
            if f.endswith((".txt",".asc",".md")):
                for line in open(os.path.join(dp,f),encoding="utf-8",errors="ignore"):
                    line=line.strip()
                    if 1<=len(line)<=120: K.add(line)
    for w in open("../data/words.txt"): w=w.strip(); K|={w,w.lower(),w.title()}
    K|={str(i) for i in range(100001)}
    K|={"3301","cicada","Cicada","CICADA","cicada3301","Cicada3301","Cicada 3301","liber primus","Liber Primus","LIBER PRIMUS","LiberPrimus","divinity","DIVINITY","firfumferenfe","FIRFUMFERENFE","instar","INSTAR","primes","totient","1033","3258","emerge","circumference","CIRCUMFERENCE","parable","an end","AN END","koan","welcome","pilgrim","self-reliance","Self-Reliance","Default key",""}
    return sorted(K)
_BM={}
def init(imgs):
    global _BM
    _BM={n:bitmap_from_jpeg(I+"liber-primus__images--full/%s.jpg"%n) for n in imgs}
def job(chunk):
    hits=[]
    for k in chunk:
        kb=k.encode("utf-8")
        enc0=initkey(b"Encryption",kb); 
        for n,bm in _BM.items():
            it=Iter(kb); enc=enc0.copy()
            try: hdr=[retrbyte(bm,it)^enc.getbyte() for _ in range(4)]
            except IndexError: continue
            dl=hdr[2]|(hdr[3]<<8)
            if dl==0 or dl>len(bm)//16 or dl==58152: continue
            r=extract(bm,kb,maxlen=48)
            if not r: continue
            d=r[1]; pr=sum(32<=b<127 or b in (9,10,13) for b in d)/max(1,len(d))
            if pr>=0.85 or any(d.startswith(m) for m in MAGIC):
                hits.append((n,k,dl,pr,d))
    return hits
if __name__=="__main__":
    imgs=sys.argv[1].split(",")
    K=keys(); print("keys:",len(K),"images:",len(imgs),flush=True)
    chunks=[K[i:i+500] for i in range(0,len(K),500)]
    t=time.time(); allh=[]
    with Pool(12,initializer=init,initargs=(imgs,)) as p:
        for i,h in enumerate(p.imap_unordered(job,chunks)):
            for x in h: print("HIT",ascii(x),flush=True); allh.append(x)
            if i%50==0: print(f"{i}/{len(chunks)} chunks, {time.time()-t:.0f}s",flush=True)
    print("DONE hits:",len(allh))
