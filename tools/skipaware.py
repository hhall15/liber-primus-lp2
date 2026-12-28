"""Skip-aware head scoring for the anti-doublet "key-skip" encryption model.
Encoder (per Dukotah/Wulfic): c_i = E(p_i, K[t]); if that equals c_{i-1}, the key value is (usually) skipped: c_i = E(p_i, K[t+1]).
Decoder: at position i (key pointer t) a skip is only possible if E(D(c_i, K[t+1]), K[t]) == c_{i-1}  (~1/29 of positions).
DFS over those branch points (max 3 skips) and return the best trigram-mean score."""
import numpy as np
from numba import njit

H = 24
KX = 28  # key values needed (H + max skips + 1)


@njit(cache=True)
def dec(x, k, cm):
    if cm == 0: return (x - k) % 29
    elif cm == 1: return (x + k) % 29
    return (k - x) % 29


@njit(cache=True)
def enc(y, k, cm):
    if cm == 0: return (y + k) % 29
    elif cm == 1: return (y - k) % 29
    return (k - y) % 29


@njit(cache=True)
def skip_score(c, K, cm, atb, T, st_i, st_s, st_sc, st_a, st_b):
    best = -99.0
    sp = 0
    st_i[0] = 0; st_s[0] = 0; st_sc[0] = 0.0; st_a[0] = -1; st_b[0] = -1; sp = 1
    while sp > 0:
        sp -= 1
        i = st_i[sp]; s = st_s[sp]; sc = st_sc[sp]; a = st_a[sp]; b = st_b[sp]
        while i < H:
            if i > 0 and s < 3 and sp < st_i.shape[0]:
                y1 = dec(c[i], K[i + s + 1], cm)
                if enc(y1, K[i + s], cm) == c[i - 1]:
                    p1 = 28 - y1 if atb == 1 else y1
                    sc1 = sc + (T[a * 841 + b * 29 + p1] if a >= 0 else 0.0)
                    st_i[sp] = i + 1; st_s[sp] = s + 1; st_sc[sp] = sc1; st_a[sp] = b; st_b[sp] = p1; sp += 1
            y0 = dec(c[i], K[i + s], cm)
            p0 = 28 - y0 if atb == 1 else y0
            if a >= 0:
                sc += T[a * 841 + b * 29 + p0]
            a = b; b = p0; i += 1
        if sc / (H - 2) > best:
            best = sc / (H - 2)
    return best


@njit(cache=True)
def skip_decode(c, K, cm, atb, T, n):
    """Greedy-with-lookahead full decode for verification: at each branch choose the path with better next-8 trigram score."""
    out = np.zeros(n, dtype=np.int64)
    s = 0
    for i in range(n):
        y0 = dec(c[i], K[i + s], cm)
        take_skip = False
        if i > 0 and s < 40:
            y1 = dec(c[i], K[i + s + 1], cm)
            if enc(y1, K[i + s], cm) == c[i - 1]:
                # compare 8-rune lookahead
                sc0 = 0.0; sc1 = 0.0
                a0 = out[i - 2] if i >= 2 else 0; b0 = out[i - 1]
                a1 = a0; b1 = b0
                for j in range(8):
                    if i + j >= n: break
                    q0 = dec(c[i + j], K[i + j + s], cm); q0 = 28 - q0 if atb == 1 else q0
                    q1 = dec(c[i + j], K[i + j + s + 1], cm); q1 = 28 - q1 if atb == 1 else q1
                    sc0 += T[a0 * 841 + b0 * 29 + q0]; a0 = b0; b0 = q0
                    sc1 += T[a1 * 841 + b1 * 29 + q1]; a1 = b1; b1 = q1
                take_skip = sc1 > sc0
        if take_skip:
            s += 1
            y0 = dec(c[i], K[i + s], cm)
        out[i] = 28 - y0 if atb == 1 else y0
    return out
