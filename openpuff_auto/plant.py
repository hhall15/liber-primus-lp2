"""Planted positive control: Hide plant.txt into a copy of page 17 (v4.00, A only, JPEG <level>), then Unhide it with the sweep driver."""
import os, sys, time, glob, shutil
sys.stdout.reconfigure(encoding="utf-8")
from pywinauto import Application
from op import OP, HITS, tsel
EXE = r"C:\path\to\cicada\dl_openpuff400\x20130723102540\OpenPuff\OpenPuff.exe"
PIN = os.path.join(HITS, "_plant_in"); LEVEL = sys.argv[1] if len(sys.argv) > 1 else "Maximum"; PW = "33011033"

class Hider(OP):
    def __init__(self, exe, slot):
        self.app = Application(backend="win32").start(exe, work_dir=os.path.dirname(exe))
        self.main = self.app.window(title_re=r"OpenPuff v4\.0\d - Steg.*"); self.main.wait("ready", timeout=20)
        self.main_h = self.main.wrapper_object().handle
        self.main.child_window(control_id=1000).click()
        self.dlg = self.app.window(title_re=r"OpenPuff v4\.0\d - Data Hiding"); self.dlg.wait("exists", timeout=20); time.sleep(1)
        self.dlg_h = self.dlg.wrapper_object().handle
        self.slot = "_tmp%d" % slot; self.out = os.path.join(HITS, self.slot)
    def openfile(self, btn, path):
        self.dlg.child_window(control_id=btn).click()
        op = self.app.window(title="Open", class_name="#32770"); op.wait("exists", timeout=15); time.sleep(.8)
        op.child_window(control_id=1148, class_name="Edit").set_edit_text(path)
        op.wrapper_object().send_message(0x0111, 1, 0)
        for _ in range(50):
            time.sleep(.2)
            if not op.exists(): break
        time.sleep(2)
    def run(self):
        d = self.dlg
        for cid in (1012, 1013):
            if d.child_window(control_id=cid).get_check_state():
                d.child_window(control_id=cid).wrapper_object().post_message(0x00F5, 0, 0)  # async BM_CLICK
                for _ in range(30):
                    time.sleep(.3)
                    ys = [c for w in self._popups() for c in w.children() if c.window_text() == "&Yes"]
                    if ys: ys[0].post_message(0x00F5, 0, 0); time.sleep(.5); break
        print("B/C states:", d.child_window(control_id=1012).get_check_state(), d.child_window(control_id=1013).get_check_state())
        d.child_window(control_id=1009).set_edit_text(PW)
        self.openfile(1017, os.path.join(PIN, "plant.txt"))
        self.openfile(1019, os.path.join(PIN, "p17.jpg"))
        tree = d.child_window(control_id=1023).wrapper_object()
        root = [r for r in tree.roots() if r.text().lower().startswith("jpeg")][0]; root.expand()
        tsel([c for c in root.children() if c.text().endswith("- " + LEVEL)][0]); time.sleep(1)
        print("target size:", d.child_window(control_id=1016).window_text(), "| capacity:", d.child_window(control_id=1022).window_text())
        for f in glob.glob(os.path.join(self.out, "*")): os.remove(f)
        d.child_window(control_id=1026).wrapper_object().post_message(0x00F5, 0, 0)
        t0 = time.time(); picked = False
        while time.time() - t0 < 120:
            time.sleep(.3)
            for w in self._popups():
                t = w.window_text()
                if t == "Browse for Folder" and not picked: self._pick_folder(w); picked = True; break
                if t and t != "Browse for Folder" and "Hiding" not in t and "Adding" not in t:
                    msg = " | ".join(c.window_text() for c in w.descendants() if c.class_name() == "Static" and c.window_text())
                    print("HIDE result:", t, ":", msg.replace("\r", " ").replace("\n", " ")[:200])
                    try: [c for c in w.children() if c.class_name() == "Button"][0].post_message(0x00F5, 0, 0)
                    except Exception: pass
                    return glob.glob(os.path.join(self.out, "*"))
        return []

h = Hider(EXE, 1)
try: outs = h.run()
finally: h.close()
print("hide output:", outs)
if outs:
    stego = os.path.join(PIN, "stego_%s.jpg" % LEVEL.replace(" ", "")); shutil.copy2(outs[0], stego)
    o = OP(EXE, 0)
    try:
        print("unhide pw:", o.set_pw(PW), "| carrier:", o.set_carriers([stego]), "| lvl:", o.set_level("Jpeg", LEVEL))
        ok, msg, files = o.unhide(); print("UNHIDE ->", ok, msg.replace("\r"," ").replace("\n"," ")[:150])
        for f in files: print("RECOVERED", os.path.basename(f), open(f, "rb").read())
        # negative control on the same stego: wrong level and wrong password must fail
        o2 = o.set_level("Jpeg", "Minimum" if LEVEL != "Minimum" else "Maximum"); ok2, m2, f2 = o.unhide(); print("wrong level ->", bool(f2), m2[:60])
        o.set_level("Jpeg", LEVEL); o.set_pw("33011103"); ok3, m3, f3 = o.unhide(); print("wrong pw ->", bool(f3), m3[:60])
    finally: o.close()
