import sys,os,re,hashlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")
from Crypto.Hash import keccak, SHA512, SHA3_512
import gostcrypto
from hashes512 import whirlpool, blake512, skein512
TARGET="36367763ab73783c7af284446c59466b4cd653239a311cb7116d4618dee09a8425893dc7500b464fdaf1672d7bef5e891c6e2274568926a49fb4f45132c2a8b4"
T=bytes.fromhex(TARGET); prefixes={T[:4], T[::-1][:4]}
fast={
 "sha512":lambda d:hashlib.sha512(d).digest(),
 "sha3_512":lambda d:hashlib.sha3_512(d).digest(),
 "blake2b":lambda d:hashlib.blake2b(d).digest(),
 "keccak512":lambda d:keccak.new(digest_bits=512,data=d).digest(),
 "shake256":lambda d:hashlib.shake_256(d).digest(64),
 "sha512x2":lambda d:hashlib.sha512(hashlib.sha512(d).digest()).digest(),
 "sha512hex2":lambda d:hashlib.sha512(hashlib.sha512(d).hexdigest().encode()).digest(),
}
slow={
 "whirlpool":whirlpool, "blake512":blake512, "skein512":skein512,
 "streebog512":lambda d:gostcrypto.gosthash.new('streebog512',data=d).digest(),
}
hits=[]; n=0
def check(label,d,allow_slow):
    global n
    algs=dict(fast); 
    if allow_slow: algs.update(slow)
    for a,f in algs.items():
        h=bytes(f(d)); n+=1
        if h==T or h[::-1]==T: hits.append(("FULL",a,label)); print("!!!! FULL HIT",a,label,flush=True)
        elif h[:4] in prefixes: hits.append(("prefix",a,label))
root=os.path.join(HERE:=os.path.dirname(os.path.abspath(__file__)),"..","archive","iddqd")
files=[os.path.join(dp,f) for dp,_,fs in os.walk(root) for f in fs]
strings=set()
for p in files:
    d=open(p,"rb").read()
    check("FILE "+os.path.relpath(p,root),d,len(d)<6000)
    if len(d)<3_000_000 and not p.lower().endswith((".jpg",".png",".gif",".mp3",".zip",".ttf",".bmp",".wav")):
        t=d.decode("utf-8","ignore")
        for line in t.splitlines():
            line=line.strip()
            if 3<=len(line)<=200: strings.add(line)
        for m in re.findall(r"[a-z2-7]{16}\.onion",t): strings.add(m); strings.add("http://"+m); strings.add("http://"+m+"/"); strings.add(m[:-6])
extra=["3301","1033","cicada","Cicada 3301","Liber Primus","LIBER PRIMUS","the primes are sacred","divinity","DIVINITY","an end","parable","instar","the deep web","within the deep web there exists a page that hashes to","circumference","firfumferenfe","emerge","Self-Reliance"]
strings|=set(extra)
print("files:",len(files),"strings:",len(strings),flush=True)
for s in strings:
    for v in {s, s+"\n", s+"\r\n", s.lower(), s.upper()}:
        check("STR "+repr(v)[:80], v.encode("utf-8"), True)
print("hash evaluations:",n)
print("full hits:",[h for h in hits if h[0]=="FULL"])
print("32-bit prefix coincidences:",len([h for h in hits if h[0]=="prefix"]), [h for h in hits if h[0]=="prefix"][:5])
