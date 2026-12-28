"""Pure-Python 512-bit hashes not in hashlib: Whirlpool, BLAKE-512 (SHA-3 finalist), Skein-512-512."""
import struct

M64 = (1 << 64) - 1

# ---------------- Whirlpool ----------------
_E = [1, 0xB, 9, 0xC, 0xD, 6, 0xF, 3, 0xE, 8, 7, 4, 0xA, 2, 5, 0]
_R = [7, 0xC, 0xB, 0xD, 0xE, 4, 9, 0xF, 6, 3, 8, 0xA, 2, 5, 1, 0]
_Ei = [0] * 16
for _i, _v in enumerate(_E):
    _Ei[_v] = _i
SBOX = []
for u in range(256):
    a, b = _E[u >> 4], _Ei[u & 15]
    r = _R[a ^ b]
    SBOX.append((_E[a ^ r] << 4) | _Ei[b ^ r])


def _gm(a, b):
    p = 0
    while b:
        if b & 1:
            p ^= a
        a <<= 1
        if a & 0x100:
            a ^= 0x11D
        b >>= 1
    return p


_CV = [1, 1, 4, 1, 8, 5, 2, 9]
_MUL = [[_gm(x, c) for x in range(256)] for c in range(10)]
_RC = [[SBOX[8 * (r - 1) + j] for j in range(8)] for r in range(1, 11)]


def _rho(a, k):
    # gamma
    g = [SBOX[x] for x in a]
    # pi: b[i][j] = g[(i-j)%8][j]
    p = [g[((i - j) % 8) * 8 + j] for i in range(8) for j in range(8)]
    # theta: b[i][j] = xor_k p[i][k]*C[k][j], C[k][j] = CV[(j-k)%8]
    out = [0] * 64
    for i in range(8):
        row = p[i * 8:i * 8 + 8]
        for j in range(8):
            v = 0
            for kk in range(8):
                v ^= _MUL[_CV[(j - kk) % 8]][row[kk]]
            out[i * 8 + j] = v ^ k[i * 8 + j]
    return out


def whirlpool(data: bytes) -> bytes:
    L = len(data) * 8
    m = data + b"\x80"
    while (len(m) % 64) != 32:
        m += b"\x00"
    m += L.to_bytes(32, "big")
    H = [0] * 64
    for off in range(0, len(m), 64):
        blk = list(m[off:off + 64])
        K = H[:]
        st = [blk[i] ^ K[i] for i in range(64)]
        for r in range(10):
            rc = _RC[r] + [0] * 56
            K = _rho(K, rc)
            st = _rho(st, K)
        H = [st[i] ^ H[i] ^ blk[i] for i in range(64)]
    return bytes(H)


# ---------------- BLAKE-512 ----------------
_BIV = [0x6A09E667F3BCC908, 0xBB67AE8584CAA73B, 0x3C6EF372FE94F82B, 0xA54FF53A5F1D36F1,
        0x510E527FADE682D1, 0x9B05688C2B3E6C1F, 0x1F83D9ABFB41BD6B, 0x5BE0CD19137E2179]
_BU = [0x243F6A8885A308D3, 0x13198A2E03707344, 0xA4093822299F31D0, 0x082EFA98EC4E6C89,
       0x452821E638D01377, 0xBE5466CF34E90C6C, 0xC0AC29B7C97C50DD, 0x3F84D5B5B5470917,
       0x9216D5D98979FB1B, 0xD1310BA698DFB5AC, 0x2FFD72DBD01ADFB7, 0xB8E1AFED6A267E96,
       0xBA7C9045F12C7F99, 0x24A19947B3916CF7, 0x0801F2E2858EFC16, 0x636920D871574E69]
_SIG = [[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15],
        [14, 10, 4, 8, 9, 15, 13, 6, 1, 12, 0, 2, 11, 7, 5, 3],
        [11, 8, 12, 0, 5, 2, 15, 13, 10, 14, 3, 6, 7, 1, 9, 4],
        [7, 9, 3, 1, 13, 12, 11, 14, 2, 6, 5, 10, 4, 0, 15, 8],
        [9, 0, 5, 7, 2, 4, 10, 15, 14, 1, 11, 12, 6, 8, 3, 13],
        [2, 12, 6, 10, 0, 11, 8, 3, 4, 13, 7, 5, 15, 14, 1, 9],
        [12, 5, 1, 15, 14, 13, 4, 10, 0, 7, 6, 3, 9, 2, 8, 11],
        [13, 11, 7, 14, 12, 1, 3, 9, 5, 0, 15, 4, 8, 6, 2, 10],
        [6, 15, 14, 9, 11, 3, 0, 8, 12, 2, 13, 7, 1, 4, 10, 5],
        [10, 2, 8, 4, 7, 6, 1, 5, 15, 11, 9, 14, 3, 12, 13, 0]]


def _ror(x, n):
    return ((x >> n) | (x << (64 - n))) & M64


def _blake_comp(h, m, t):
    v = h[:] + [_BU[0], _BU[1], _BU[2], _BU[3],
                t & M64 ^ _BU[4], t & M64 ^ _BU[5], (t >> 64) ^ _BU[6], (t >> 64) ^ _BU[7]]
    for r in range(16):
        s = _SIG[r % 10]
        for i, (a, b, c, d) in enumerate([(0, 4, 8, 12), (1, 5, 9, 13), (2, 6, 10, 14), (3, 7, 11, 15),
                                          (0, 5, 10, 15), (1, 6, 11, 12), (2, 7, 8, 13), (3, 4, 9, 14)]):
            v[a] = (v[a] + v[b] + (m[s[2 * i]] ^ _BU[s[2 * i + 1]])) & M64
            v[d] = _ror(v[d] ^ v[a], 32)
            v[c] = (v[c] + v[d]) & M64
            v[b] = _ror(v[b] ^ v[c], 25)
            v[a] = (v[a] + v[b] + (m[s[2 * i + 1]] ^ _BU[s[2 * i]])) & M64
            v[d] = _ror(v[d] ^ v[a], 16)
            v[c] = (v[c] + v[d]) & M64
            v[b] = _ror(v[b] ^ v[c], 11)
    return [h[i] ^ v[i] ^ v[i + 8] for i in range(8)]


def blake512(data: bytes) -> bytes:
    L = len(data) * 8
    m = bytearray(data) + b"\x80"
    while len(m) % 128 != 112:
        m += b"\x00"
    m[-1] |= 1
    m += L.to_bytes(16, "big")
    h = _BIV[:]
    nblocks = len(m) // 128
    for bi in range(nblocks):
        blk = list(struct.unpack(">16Q", bytes(m[bi * 128:(bi + 1) * 128])))
        start = bi * 1024
        if start >= L and not (L == 0 and bi == 0 and False):
            t = 0 if start >= L else None
        if start < L:
            t = min(L, start + 1024)
        else:
            t = 0
        h = _blake_comp(h, blk, t)
    return struct.pack(">8Q", *h)


# ---------------- Skein-512-512 ----------------
_SR = [[46, 36, 19, 37], [33, 27, 14, 42], [17, 49, 36, 39], [44, 9, 54, 56],
       [39, 30, 34, 24], [13, 50, 10, 17], [25, 29, 39, 43], [8, 35, 56, 22]]
_SP = [2, 1, 4, 7, 6, 5, 0, 3]
_C240 = 0x1BD11BDAA9FC1A22


def _rol(x, n):
    return ((x << n) | (x >> (64 - n))) & M64


def _threefish(key, tweak, block):
    k = key + [0]
    k[8] = _C240
    for i in range(8):
        k[8] ^= key[i]
    t = [tweak[0], tweak[1], tweak[0] ^ tweak[1]]

    def sub(s):
        out = [k[(s + i) % 9] for i in range(8)]
        out[5] = (out[5] + t[s % 3]) & M64
        out[6] = (out[6] + t[(s + 1) % 3]) & M64
        out[7] = (out[7] + s) & M64
        return out

    v = block[:]
    for d in range(72):
        if d % 4 == 0:
            sk = sub(d // 4)
            v = [(v[i] + sk[i]) & M64 for i in range(8)]
        for j in range(4):
            x0, x1 = v[2 * j], v[2 * j + 1]
            y0 = (x0 + x1) & M64
            v[2 * j], v[2 * j + 1] = y0, _rol(x1, _SR[d % 8][j]) ^ y0
        v = [v[_SP[i]] for i in range(8)]
    sk = sub(18)
    return [(v[i] + sk[i]) & M64 for i in range(8)]


def _ubi(G, msg, typ):
    if len(msg) == 0:
        blocks = [b"\x00" * 64]
    else:
        blocks = [msg[i:i + 64] for i in range(0, len(msg), 64)]
    pos = 0
    for bi, b in enumerate(blocks):
        real = len(b) if len(msg) else 0
        pos += real
        bb = b + b"\x00" * (64 - len(b))
        flags = (typ << 56) | ((1 << 62) if bi == 0 else 0) | ((1 << 63) if bi == len(blocks) - 1 else 0)
        M = list(struct.unpack("<8Q", bb))
        E = _threefish(G, [pos, flags], M)
        G = [E[i] ^ M[i] for i in range(8)]
    return G


def skein512(data: bytes) -> bytes:
    cfg = struct.pack("<IHHQ", 0x33414853, 1, 0, 512) + b"\x00" * 16
    G = _ubi([0] * 8, cfg, 4)
    G = _ubi(G, data, 48)
    G = _ubi(G, b"\x00" * 8, 63)
    return struct.pack("<8Q", *G)


if __name__ == "__main__":
    print("whirlpool ok:", whirlpool(b"").hex() == "19fa61d75522a4669b44e39c1d2e1726c530232130d407f89afee0964997f7a73e83be698b288febcf88e3e03c4f0757ea8964e59b63d93708b138cc42a66eb3")
    print("whirlpool abc:", whirlpool(b"abc").hex()[:32], "(expect 4e2448a4c6f486bb16b6562c73b4020b)")
    print("blake512 ok:", blake512(b"").hex() == "a8cfbbd73726062df0c6864dda65defe58ef0cc52a5625090fa17601e1eecd1b628e94f396ae402a00acc9eab77b4d4c2e852aaaa25a636d80af3fc7913ef5b8")
    print("blake512 0x00:", blake512(b"\x00").hex()[:32], "(expect 97961587f6d970faba6d2478045de6d1)")
    print("skein512 ok:", skein512(b"").hex() == "bc5b4c50925519c290cc634277ae3d6257212395cba733bbad37a4af0fa06af41fca7903d06564fea7a2d3730dbdb80c1f85562dfcc070334ea4d1d9e72cba7a")
    print("skein512 0xff:", skein512(b"\xff").hex()[:32], "(expect 71b7bce6fe6452227b9ced6014249e5b)")
