import numpy as np, t7_prediction_check as T
rng = np.random.default_rng(7); n = 12947; lens = [729, 1145, 1729, 1894, 1021, 1524, 1589, 3316]; fails = 0; R = 100
for r in range(R):
    plain = rng.integers(0, 29, n); K = rng.integers(0, 29, 3 * n); c = np.zeros(n, np.int64); key = np.zeros(n, np.int64); sk = np.zeros(n, np.int64); t = 0
    for i in range(n):
        while True:
            y = (plain[i] + K[t]) % 29
            if i and y == c[i - 1] and rng.random() < 0.81: t += 1; sk[i] += 1; continue
            break
        c[i] = y; key[i] = K[t]; t += 1
    v = T.check(c, lens, plain, key, sk); fails += v["verdict"].startswith("FAIL")
print(f"true-key false-FAIL rate: {fails}/{R}")
