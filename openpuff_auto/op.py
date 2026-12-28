"""OpenPuff GUI driver (pywinauto, win32 backend, window messages only - no mouse/keyboard takeover except
an Enter key in the file dialog). Screenshots: OpenPuff's own window only."""
import os, sys, time, glob, shutil, warnings
warnings.filterwarnings("ignore")
from pywinauto import Application, Desktop

HITS = r"C:\path\to\cicada\openpuff_hits"
def tsel(it):
    """TVM_SELECTITEM/TVGN_CARET without pywinauto's set_focus (which needs an active desktop)."""
    return it.tree_ctrl.send_message(0x110B, 9, it.elem)


LEVELS = ["Minimum", "Very Low", "Low", "Medium", "High", "Very High", "Maximum"]


class OP:
    def __init__(self, exe, slot=0):
        self.app = Application(backend="win32").start(exe, work_dir=os.path.dirname(exe))
        self.main = self.app.window(title_re=r"OpenPuff v4\.0\d - Steg.*")
        self.main.wait("ready", timeout=180)
        self.main_h = self.main.wrapper_object().handle
        self.main.child_window(control_id=1001).click()
        self.dlg = self.app.window(title_re=r"OpenPuff v4\.0\d - Data Unhiding")
        self.dlg.wait("ready", timeout=180)
        self.dlg_h = self.dlg.wrapper_object().handle
        self.slot = "_tmp%d" % slot
        self.out = os.path.join(HITS, self.slot)
        os.makedirs(self.out, exist_ok=True)

    def close(self):
        try: self.app.kill()
        except Exception: pass

    # ---------- passwords
    def set_pw(self, a, b=None, c=None):
        d = self.dlg
        for cid, val in ((1042, b), (1043, c)):
            box = d.child_window(control_id=cid)
            want = 1 if val else 0
            if box.get_check_state() != want: box.click()
        d.child_window(control_id=1039).set_edit_text(a)
        if b: d.child_window(control_id=1040).set_edit_text(b)
        if c: d.child_window(control_id=1041).set_edit_text(c)
        return d.child_window(control_id=1044).window_text()

    # ---------- carriers
    def set_carriers(self, paths):
        d = self.dlg
        d.child_window(control_id=1047).click()  # Clear
        folder = os.path.dirname(paths[0])
        assert all(os.path.dirname(p) == folder for p in paths)
        d.child_window(control_id=1046).click_input() if False else d.child_window(control_id=1046).click()
        op = self.app.window(title="Open", class_name="#32770"); op.wait("exists", timeout=120); time.sleep(.8)
        ok_ = lambda: op.wrapper_object().send_message(0x0111, 1, 0)  # WM_COMMAND IDOK, works with no active desktop
        e = op.child_window(control_id=1148, class_name="Edit")
        if len(paths) == 1:
            e.set_edit_text(paths[0]); ok_()
        else:
            e.set_edit_text(folder); ok_(); time.sleep(1)
            e.set_edit_text(" ".join(f'"{os.path.basename(p)}"' for p in paths)); ok_()
        for _ in range(600):
            time.sleep(.2)
            if not op.exists(): break
        return self.wait_bytes()

    def wait_bytes(self, timeout=120):
        """Carrier loading / level changes are async: wait until the byte count is non-zero and stable for 1.5 s."""
        t0 = time.time(); last = None; since = time.time()
        while time.time() - t0 < timeout:
            time.sleep(.25)
            s = self.selected()
            if s != last: last = s; since = time.time()
            elif s != "0 bytes" and time.time() - since > 1.5: return s
        return last

    def selected(self):
        return self.dlg.child_window(control_id=1048).window_text().strip()

    # ---------- bit selection
    def set_level(self, fmt, level):
        tree = self.dlg.child_window(control_id=1049).wrapper_object()
        root = [r for r in tree.roots() if r.text().lower().startswith(fmt.lower())][0]
        root.expand()
        item = [c for c in root.children() if c.text().endswith("- " + level)][0]
        tsel(item); time.sleep(.3)
        return self.wait_bytes()

    # ---------- run
    def _popups(self):
        skip = {self.dlg_h, self.main_h}
        out = []
        for w in Desktop(backend="win32").windows(process=self.app.process):
            try:
                if w.handle in skip or not w.is_visible() or w.class_name() != "#32770": continue
                t = w.window_text()
                if t and "Data Unhiding" not in t and "Steganography" not in t and "Unhiding Carriers" not in t: out.append(w)
            except Exception: pass
        return out

    def _pick_folder(self, b):
        t = [c for c in b.descendants() if c.class_name() == "SysTreeView32"][0]
        def find(items, name):
            for it in items:
                if it.text() == name: return it
            raise RuntimeError("folder item missing: " + name)
        desk = t.roots()[0]; desk.expand(); time.sleep(.3)
        home = find(desk.children(), os.environ.get("USERNAME_DISPLAY", os.path.basename(os.path.expanduser("~")))); home.expand(); time.sleep(.5)
        cic = find(home.children(), "cicada"); cic.expand(); time.sleep(.5)
        oh = find(cic.children(), "openpuff_hits"); oh.expand(); time.sleep(.5)
        tsel(find(oh.children(), self.slot)); time.sleep(.3)
        [c for c in b.children() if c.control_id() == 1][0].post_message(0x00F5, 0, 0)

    def unhide(self, timeout=1800):
        """Returns (ok, message, files)."""
        for f in glob.glob(os.path.join(self.out, "*")): os.remove(f)
        for w in self._popups():
            if "Task Report" in w.window_text(): w.post_message(0x0010, 0, 0)
        time.sleep(.3)
        self.dlg.child_window(control_id=1051).wrapper_object().post_message(0x00F5, 0, 0)
        t0 = time.time(); picked = False
        while time.time() - t0 < timeout:
            time.sleep(.3)
            for w in self._popups():
                title = w.window_text()
                if "Task Report" in title:            # follows a successful unhide; just close it
                    w.post_message(0x0010, 0, 0); continue
                if title == "Browse for Folder" and not picked:
                    self._pick_folder(w); picked = True; break
                if title and title != "Browse for Folder":
                    msg = " | ".join(c.window_text() for c in w.descendants() if c.class_name() == "Static" and c.window_text())
                    files = glob.glob(os.path.join(self.out, "*"))
                    if "Report" in title or "Unhiding" in title or "Done" in title or files:
                        time.sleep(1); files = glob.glob(os.path.join(self.out, "*"))
                    if not ("error" in title.lower() or "interrupt" in title.lower()):
                        try: w.capture_as_image().save(os.path.join(HITS, "popup_%d.png" % int(time.time())))
                        except Exception: pass
                    try: [c for c in w.children() if c.class_name() == "Button"][0].post_message(0x00F5, 0, 0)   # OK / close
                    except Exception:
                        try: w.close()
                        except Exception: pass
                    ok = bool(files) or ("error" not in title.lower() and "interrupt" not in title.lower())
                    return ok, f"{title}: {msg}", files
        return False, "TIMEOUT", []
