"""Liber Primus core: Gematria Primus, parsing, ciphers, scoring."""
import os, re, math
from collections import Counter

RUNES = "ᚠᚢᚦᚩᚱᚳᚷᚹᚻᚾᛁᛄᛇᛈᛉᛋᛏᛒᛖᛗᛚᛝᛟᛞᚪᚫᚣᛡᛠ"
LAT = ["F","U","TH","O","R","C","G","W","H","N","I","J","EO","P","X","S","T","B","E","M","L","NG","OE","D","A","AE","Y","IA","EA"]
PRIMES = [2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97,101,103,107,109]
N = 29
R2I = {r: i for i, r in enumerate(RUNES)}

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")


def load_sections():
    """Split master transcription into segments by '$'. Returns list of raw strings."""
    txt = open(os.path.join(DATA, "lp.txt"), encoding="utf-8").read()
    body = txt.split("Page     : %", 1)[1]
    segs = [s for s in body.split("$")]
    return [s for s in segs if any(c in R2I for c in s)]


def runes_only(s):
    return [R2I[c] for c in s if c in R2I]


def to_latin(idx):
    return "".join(LAT[i] for i in idx)


def render(raw, plain_iter):
    """Re-insert word separators: replace each rune in raw with next plaintext index."""
    out = []
    it = iter(plain_iter)
    for c in raw:
        if c in R2I:
            out.append(LAT[next(it)])
        elif c == "-":
            out.append(" ")
        elif c in ".&§":
            out.append(". ")
        elif c in "/%\n":
            continue
        elif c.isdigit():
            out.append(c)
    return "".join(out)


# ---------- ciphers (all operate on index lists, return plaintext indices) ----------

def atbash(c):
    return [N - 1 - x for x in c]


def shift(c, k):
    return [(x - k) % N for x in c]


def vigenere(c, key, skip_f=True, atb=False, mode="sub", skip_positions=()):
    """Subtractive Vigenère. If skip_f, ciphertext F (index 0) passes through and does not consume key."""
    out, j = [], 0
    for pos, x in enumerate(c):
        if (skip_f and x == 0 and pos not in ()) or pos in skip_positions:
            out.append(x)
            continue
        k = key[j % len(key)]
        j += 1
        y = (x - k) % N if mode == "sub" else (x + k) % N if mode == "add" else (k - x) % N
        out.append(N - 1 - y if atb else y)
    return out


def stream(c, ks, skip_f=True, mode="sub", atb=False, exempt=()):
    """Running-key stream cipher; ks is an iterator of shift values."""
    out, it = [], iter(ks)
    for pos, x in enumerate(c):
        if skip_f and x == 0 and pos not in exempt:
            out.append(x)
            continue
        k = next(it) % N
        y = (x - k) % N if mode == "sub" else (x + k) % N if mode == "add" else (k - x) % N
        out.append(N - 1 - y if atb else y)
    return out


def prime_gen():
    n = 2
    while True:
        if all(n % p for p in range(2, int(n ** 0.5) + 1)):
            yield n
        n += 1


def totient_primes():
    for p in prime_gen():
        yield p - 1


# ---------- scoring ----------
# English-letter-ish unigram frequencies mapped onto the 29 runes (from solved LP text).
def ioc(idx):
    n = len(idx)
    if n < 2:
        return 0.0
    c = Counter(idx)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1)) * N


_QUAD = None


def load_quads():
    global _QUAD
    if _QUAD is None:
        p = os.path.join(DATA, "rune_ngrams.txt")
        d = {}
        if os.path.exists(p):
            tot = 0
            for line in open(p, encoding="utf-8"):
                k, v = line.rsplit(" ", 1)
                d[tuple(int(x) for x in k.split(","))] = int(v)
                tot += int(v)
            d = {k: math.log10(v / tot) for k, v in d.items()}
            d["_floor"] = math.log10(0.01 / tot)
        _QUAD = d
    return _QUAD


def ngram_score(idx, n=3):
    q = load_quads()
    if not q:
        return 0.0
    fl = q["_floor"]
    s = 0.0
    for i in range(len(idx) - n + 1):
        s += q.get(tuple(idx[i:i + n]), fl)
    return s / max(1, len(idx) - n + 1)
