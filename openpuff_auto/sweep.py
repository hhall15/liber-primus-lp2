"""OpenPuff v4.00 (2012 build, verified on the 2014 Interconnectedness MP3) sweep over the unsolved LP2 pages.
Usage: py sweep.py <worker> <nworkers>. Results appended to openpuff_hits/results.tsv; hits copied to openpuff_hits/HIT_*."""
import os, sys, time, shutil, traceback
sys.stdout.reconfigure(encoding="utf-8")
from op import OP, HITS, LEVELS
EXE = r"C:\path\to\cicada\dl_openpuff400\x20130723102540\OpenPuff\OpenPuff.exe"
IMG = r"C:\path\to\cicada\archive\iddqd\iddqd-master\liber-primus__images--full"
RES = os.path.join(HITS, "results.tsv")

def jobs2():
    """PHASE=2: extra Cicada-derived passwords at Maximum + Medium, 56-chain then single pages."""
    stego = os.path.join(HITS, "_plant_in", "stego_Maximum.jpg")
    pages = [os.path.join(IMG, "%02d.jpg" % i) for i in range(17, 73)]
    pws = [l.strip() for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "passwords_phase2.txt"), encoding="utf-8") if l.strip() and not l.startswith("#")]
    J = [("CONTROL_stego17_p2", [stego], ("33011033", None, None), "Maximum")]
    for lv in ("Maximum", "Medium"):
        for pw in pws: J.append(("chain17-72", pages, (pw, None, None), lv))
    for lv in ("Maximum", "Medium"):
        for pw in pws:
            for p in pages: J.append((os.path.basename(p), [p], (pw, None, None), lv))
    J.append(("CONTROL_stego17_p2end", [stego], ("33011033", None, None), "Maximum"))
    return J

def jobs():
    if os.environ.get("PHASE") == "2": return jobs2()
    stego = os.path.join(HITS, "_plant_in", "stego_Maximum.jpg")
    J = [("CONTROL_stego17", [stego], ("33011033", None, None), "Maximum")]   # must HIT, proves the run is live
    pages = [os.path.join(IMG, "%02d.jpg" % i) for i in range(17, 73)]
    pages58 = [os.path.join(IMG, "%02d.jpg" % i) for i in range(17, 75)]   # FlareZ123's published-order chain incl. 73-74
    real, typo = ("33011033", None, None), ("33011103", None, None)   # 33011103 = 2024 retrospective typo (FlareZ123 #1064)
    # 1) NEW vs. FlareZ123: single pages at every level except Medium (they did Medium for all 58)
    for p in pages:
        for lv in reversed(LEVELS):
            if lv != "Medium": J.append((os.path.basename(p), [p], real, lv))
    # 2) NEW: 58-page published-order chain at the 5 levels FlareZ123 never ran (they did Medium + Maximum)
    for lv in ("High", "Very High", "Low", "Very Low", "Minimum"): J.append(("chain17-74", pages58, real, lv))
    # 3) our 56-page chain, remaining level
    J.append(("chain17-72", pages, real, "Minimum"))
    # 4) low prior: the typo password
    for lv in reversed(LEVELS): J.append(("chain17-72", pages, typo, lv))
    for p in pages:
        for lv in reversed(LEVELS): J.append((os.path.basename(p), [p], typo, lv))
    J.append(("CONTROL_stego17_end", [stego], ("33011033", None, None), "Maximum"))
    return J

def done():
    if not os.path.exists(RES): return set()
    return {tuple(l.rstrip("\n").split("\t")[:3]) for l in open(RES, encoding="utf-8")}

if __name__ == "__main__":
    w, nw = int(sys.argv[1]), int(sys.argv[2])
    D = done(); mine = [j for k, j in enumerate(jobs()) if k % nw == w and (j[0], "/".join(x or "-" for x in j[2]), j[3]) not in D]
    print(f"worker {w}: {len(mine)} jobs", flush=True)
    o = None; carriers = None
    for name, paths, pw, lv in mine:
        for attempt in range(3):
            try:
                if o is None: o = OP(EXE, w); carriers = None
                o.set_pw(*pw)
                if carriers != paths: o.set_carriers(paths); carriers = paths
                cap = o.set_level("Jpeg", lv)
                t = time.time(); ok, msg, files = o.unhide()
                break
            except Exception as e:
                traceback.print_exc(); ok, msg, files, cap = False, "EXC " + repr(e)[:120], [], "?"
                if o: o.close()
                o = None; time.sleep(2)
        tag = "HIT" if files else ("nofit" if "could fit" in msg else ("corrupt" if "corrupted" in msg else "other"))
        if files:
            dst = os.path.join(HITS, f"HIT_{name}_{pw[0]}_{lv.replace(' ','')}"); os.makedirs(dst, exist_ok=True)
            for f in files: shutil.copy2(f, dst)
        line = "\t".join([name, "/".join(x or "-" for x in pw), lv, tag, cap, msg.replace("\r", " ").replace("\n", " ")[:160]])
        open(RES, "a", encoding="utf-8").write(line + "\n")
        print(line, flush=True)
    if o: o.close()
    print(f"worker {w} DONE", flush=True)
