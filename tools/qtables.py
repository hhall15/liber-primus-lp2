import jpeglib, numpy as np, hashlib
I="C:/path/to/cicada/archive/iddqd/iddqd-master/liber-primus__images--full/"
L=np.array([16,11,10,16,24,40,51,61,12,12,14,19,26,58,60,55,14,13,16,24,40,57,69,56,14,17,22,29,51,87,80,62,18,22,37,56,68,109,103,77,24,35,55,64,81,104,113,92,49,64,78,87,103,121,120,101,72,92,95,98,112,100,103,99]).reshape(8,8)
C=np.array([17,18,24,47,99,99,99,99,18,21,26,66,99,99,99,99,24,26,56,99,99,99,99,99,47,66,99,99,99,99,99,99]+[99]*32).reshape(8,8)
def ijg(base,q):
    s=5000//q if q<50 else 200-2*q
    return np.clip((base*s+50)//100,1,255)
def quality(qt):
    for q in range(1,101):
        if np.array_equal(ijg(L,q),qt): return q
    return None
msg={0,1,2,3,8,10,11,12,13}
for i in list(range(17))+[17,33]:
    im=jpeglib.read_dct(I+f"{i:02d}.jpg")
    qt=im.qt
    print(f"{i:02d} {'MSG ' if i in msg else '    '} tables={len(qt)} luma-IJG-quality={quality(qt[0])}  luma[0,:4]={qt[0][0][:4]}")
