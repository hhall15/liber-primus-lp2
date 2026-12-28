import time, sys, warnings; warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")
from pywinauto import Application
app=Application(backend="win32").connect(path="OpenPuff.exe")
dlg=app.window(title="OpenPuff v4.01 - Data Unhiding")
tree=dlg.child_window(control_id=1049).wrapper_object()
try:
    for r in tree.roots():
        print("ROOT", repr(r.text()))
        r.expand()
        for ch in r.children(): print("    ", repr(ch.text()), ch.is_checked() if hasattr(ch,'is_checked') else '')
except Exception as e: print("tree err", e)
