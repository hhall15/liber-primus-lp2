"""Numba Whirlpool (byte-level port of hashes512.whirlpool, validated against it and the ISO test vector)."""
import numpy as np
from numba import njit
from hashes512 import SBOX, _MUL, _CV, _RC

SB = np.array(SBOX, dtype=np.int64)
MUL = np.array(_MUL, dtype=np.int64)
CV = np.array(_CV, dtype=np.int64)
RC = np.zeros((10, 64), dtype=np.int64)
for r in range(10):
    RC[r, :8] = _RC[r]


@njit(cache=True)
def _rho(a, k, SB, MUL, CV, out, g, p):
    for i in range(64):
        g[i] = SB[a[i]]
    for i in range(8):
        for j in range(8):
            p[i * 8 + j] = g[((i - j) % 8) * 8 + j]
    for i in range(8):
        for j in range(8):
            v = 0
            for kk in range(8):
                v ^= MUL[CV[(j - kk) % 8], p[i * 8 + kk]]
            out[i * 8 + j] = v ^ k[i * 8 + j]


@njit(cache=True)
def _wp(m, SB, MUL, CV, RC):
    H = np.zeros(64, dtype=np.int64)
    K = np.zeros(64, dtype=np.int64); st = np.zeros(64, dtype=np.int64)
    t1 = np.zeros(64, dtype=np.int64); t2 = np.zeros(64, dtype=np.int64)
    g = np.zeros(64, dtype=np.int64); p = np.zeros(64, dtype=np.int64)
    for off in range(0, m.shape[0], 64):
        for i in range(64):
            K[i] = H[i]; st[i] = m[off + i] ^ H[i]
        for r in range(10):
            _rho(K, RC[r], SB, MUL, CV, t1, g, p)
            for i in range(64): K[i] = t1[i]
            _rho(st, K, SB, MUL, CV, t2, g, p)
            for i in range(64): st[i] = t2[i]
        for i in range(64):
            H[i] = st[i] ^ H[i] ^ m[off + i]
    return H


def whirlpool_fast(data: bytes) -> bytes:
    L = len(data) * 8
    m = data + b"\x80"
    pad = (32 - len(m) % 64) % 64
    m += b"\x00" * pad + L.to_bytes(32, "big")
    arr = np.frombuffer(m, dtype=np.uint8).astype(np.int64)
    return bytes(_wp(arr, SB, MUL, CV, RC).astype(np.uint8).tolist())


if __name__ == "__main__":
    import os, time
    from hashes512 import whirlpool
    assert whirlpool_fast(b"").hex().startswith("19fa61d75522a466")
    for n in (1, 31, 32, 33, 63, 64, 65, 1000):
        d = os.urandom(n); assert whirlpool_fast(d) == whirlpool(d), n
    d = os.urandom(2_000_000); t = time.time(); whirlpool_fast(d); print(f"ok; {2_000_000/(time.time()-t)/1024/1024:.2f} MB/s")
