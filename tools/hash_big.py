import sys,os,hashlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
TARGET=bytes.fromhex("36367763ab73783c7af284446c59466b4cd653239a311cb7116d4618dee09a8425893dc7500b464fdaf1672d7bef5e891c6e2274568926a49fb4f45132c2a8b4")
def job(p):
    from Crypto.Hash import keccak
    import gostcrypto
    from hashes512 import blake512, skein512
    from whirlpool_nb import whirlpool_fast
    slow={"whirlpool":whirlpool_fast,"blake512":blake512,"skein512":skein512,
          "streebog512":lambda d:gostcrypto.gosthash.new('streebog512',data=d).digest()}
    fast={"sha512":lambda d:hashlib.sha512(d).digest(),"sha3_512":lambda d:hashlib.sha3_512(d).digest(),
          "blake2b":lambda d:hashlib.blake2b(d).digest(),"keccak512":lambda d:keccak.new(digest_bits=512,data=d).digest(),
          "shake256":lambda d:hashlib.shake_256(d).digest(64),"sha512x2":lambda d:hashlib.sha512(hashlib.sha512(d).digest()).digest(),
          "sha512hex2":lambda d:hashlib.sha512(hashlib.sha512(d).hexdigest().encode()).digest()}
    d=open(p,"rb").read(); out=[]; n=0
    for label,data,algs in (("raw",d,slow),("reversed",d[::-1],{**slow,**fast})):
        for a,f in algs.items():
            h=bytes(f(data)); n+=1
            if h==TARGET or h[::-1]==TARGET: out.append(("FULL",a,label,p))
            elif h[:4]==TARGET[:4]: out.append(("prefix",a,label,p))
    return p,len(d),n,out
if __name__=="__main__":
    root=sys.argv[1]
    files=[os.path.join(dp,f) for dp,_,fs in os.walk(root) for f in fs]
    files=[f for f in files if os.path.getsize(f)>=6000]
    extra=["../data/05_hidden.jpg","../data/05_tail.bin"]
    files+= [e for e in extra if os.path.exists(e)]
    files.sort(key=os.path.getsize,reverse=True)
    print("files:",len(files),"bytes:",sum(os.path.getsize(f) for f in files),flush=True)
    tot=0; hits=[]
    with Pool(4) as pool:
        for i,(p,sz,n,out) in enumerate(pool.imap_unordered(job,files)):
            tot+=n; hits+=out
            for o in out: print("!!",o,flush=True)
            if i%25==0: print(f"{i+1}/{len(files)} done",flush=True)
    print("hash evaluations:",tot,"FULL hits:",[h for h in hits if h[0]=="FULL"],"prefix:",len([h for h in hits if h[0]=="prefix"]))
