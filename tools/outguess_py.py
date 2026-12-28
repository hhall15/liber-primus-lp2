"""Pure-Python port of OutGuess 0.2 retrieval (no error correction), from the
resurrecting-open-source-projects/outguess C source (arc.c, iterator.c, outguess.c, jdcoefct.c hook)."""
import hashlib, math
import numpy as np
import jpeglib


class ARC4:
    def __init__(self):
        self.s = list(range(256)); self.i = 0; self.j = 0

    def getbyte(self):
        s = self.s
        self.i = (self.i + 1) & 255
        si = s[self.i]
        self.j = (self.j + si) & 255
        sj = s[self.j]
        s[self.i] = sj; s[self.j] = si
        return s[(si + sj) & 255]

    def getword(self):
        return (self.getbyte() << 24) | (self.getbyte() << 16) | (self.getbyte() << 8) | self.getbyte()

    def addrandom(self, dat):
        s = self.s
        self.i = (self.i - 1) & 255
        for n in range(256):
            self.i = (self.i + 1) & 255
            si = s[self.i]
            self.j = (self.j + si + dat[n % len(dat)]) & 255
            s[self.i] = s[self.j]
            s[self.j] = si

    def copy(self):
        a = ARC4(); a.s = self.s[:]; a.i = self.i; a.j = self.j; return a


def initkey(typ: bytes, key: bytes):
    a = ARC4()
    a.addrandom(hashlib.md5(typ + key).digest())
    return a


def bitmap_from_jpeg(path):
    """LSBs of all coefficients whose value is not 0 or 1, in libjpeg MCU order (DC included)."""
    im = jpeglib.read_dct(path)
    comps = [im.Y] + ([im.Cb, im.Cr] if im.Cb is not None else [])
    samp = np.array(im.samp_factor)
    if len(comps) == 1:
        coeffs = comps[0].reshape(-1, 64)
    else:
        hmax, vmax = samp[:, 1].max(), samp[:, 0].max()  # jpeglib gives [v,h]? handle both below
        H = [int(samp[c][1]) for c in range(3)]; V = [int(samp[c][0]) for c in range(3)]
        mcux = math.ceil(im.width / (8 * max(H))); mcuy = math.ceil(im.height / (8 * max(V)))
        parts = []
        # Build index order: for each MCU row, MCU col, comp, yindex, xindex (skip blocks outside comp)
        for c in range(3):
            A = comps[c]
            bh, bw = A.shape[:2]
            # pad to MCU grid
            P = np.zeros((mcuy * V[c], mcux * H[c], 8, 8), dtype=A.dtype)
            valid = np.zeros((mcuy * V[c], mcux * H[c]), dtype=bool)
            P[:bh, :bw] = A; valid[:bh, :bw] = True
            # reshape to (mcuy, V, mcux, H, 64) -> (mcuy, mcux, V, H, 64)
            P = P.reshape(mcuy, V[c], mcux, H[c], 64).transpose(0, 2, 1, 3, 4).reshape(mcuy, mcux, V[c] * H[c], 64)
            valid = valid.reshape(mcuy, V[c], mcux, H[c]).transpose(0, 2, 1, 3).reshape(mcuy, mcux, V[c] * H[c])
            parts.append((P, valid))
        P = np.concatenate([p for p, _ in parts], axis=2)
        Vd = np.concatenate([v for _, v in parts], axis=2)
        coeffs = P[Vd]
    flat = coeffs.reshape(-1).astype(np.int64)
    use = (flat != 0) & (flat != 1)
    return (flat[use] & 1).astype(np.uint8)


class Iter:
    def __init__(self, key):
        self.skipmod = 32
        self.a = initkey(b"Seeding", key)
        self.off = self.a.getword() % self.skipmod

    def next(self):
        self.off += (self.a.getword() % self.skipmod) + 1
        return self.off

    def adapt(self, bits, datalen):
        y = bits - self.off; x = bits
        if y > x // 32:
            self.skipmod = (2 * y) // (8 * datalen)
        else:
            adj = 2 - ((x // 32) - y) / float(x // 32)
            self.skipmod = int(adj * y / (8 * datalen))
        if self.skipmod <= 0:
            self.skipmod = 1


def retrbyte(bm, it):
    tmp = 0
    for w in range(8):
        i = it.off
        if i >= len(bm):
            raise IndexError
        tmp |= int(bm[i]) << w
        it.next()
    return tmp


def extract(bm, key: bytes, maxlen=None):
    enc = initkey(b"Encryption", key)
    tas = enc.copy()
    it = Iter(key)
    try:
        hdr = [retrbyte(bm, it) for _ in range(4)]
    except IndexError:
        return None
    hdr = [b ^ enc.getbyte() for b in hdr]
    seed = hdr[0] | (hdr[1] << 8)
    datalen = hdr[2] | (hdr[3] << 8)
    if datalen == 0 or datalen > len(bm) // 8:
        return None
    if maxlen:
        datalen_read = min(datalen, maxlen)
    else:
        datalen_read = datalen
    it.a.addrandom([seed & 255, seed >> 8])
    out = bytearray(); rem = datalen
    try:
        while rem > 0 and len(out) < datalen_read:
            it.adapt(len(bm), rem)
            out.append(retrbyte(bm, it))
            rem -= 1
    except IndexError:
        pass
    return datalen, bytes(b ^ tas.getbyte() for b in out)


if __name__ == "__main__":
    import sys
    p = sys.argv[1]; key = (sys.argv[2] if len(sys.argv) > 2 else "Default key").encode()
    bm = bitmap_from_jpeg(p)
    print("usable bits:", len(bm))
    r = extract(bm, key)
    print(r[0] if r else None, r[1][:300] if r else None)
