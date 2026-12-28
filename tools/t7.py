import sys,os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import random, numpy as np
from lp import *
S=load_sections(); U=[7,8,9,11,12,13,14,15]
c=[]; [c.extend(runes_only(S[i])) for i in U]
pos=[i for i in range(1,len(c)) if c[i]==c[i-1]]
g=np.diff(pos)
def r1(g): return np.corrcoef(g[:-1],g[1:])[0,1]
obs=r1(g)
# null: same number of doublets placed uniformly at random
null=[r1(np.diff(sorted(random.sample(range(1,len(c)),len(pos))))) for _ in range(20000)]
print(f"doublets={len(pos)} lag-1 gap autocorr r={obs:.3f}  p={np.mean(np.array(null)>=obs):.4f}")
# per-1000-rune window doublet counts: overdispersion
w=np.bincount(np.array(pos)//1000); print("doublets per 1000 runes:",w.tolist(), "var/mean=%.2f"%(w.var()/w.mean()))
