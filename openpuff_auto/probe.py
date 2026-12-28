import time, sys
sys.stdout.reconfigure(encoding="utf-8")
from pywinauto import Application, Desktop
EXE=r"C:\path\to\cicada\dl_openpuff\x\OpenPuff_release\OpenPuff.exe"
app=Application(backend="win32").start(EXE, work_dir=r"C:\path\to\cicada\dl_openpuff\x\OpenPuff_release")
time.sleep(3)
for w in app.windows():
    print("WINDOW:", repr(w.window_text()), w.class_name())
    for c in w.children():
        print("   ", c.control_id(), c.class_name(), repr(c.window_text()[:50]))
