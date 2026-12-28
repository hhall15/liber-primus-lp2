import time, sys, warnings; warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")
from pywinauto import Application
app=Application(backend="win32").connect(path="OpenPuff.exe")
main=app.window(title_re="OpenPuff v4.01 - Steg.*")
main.child_window(control_id=1001).click()
time.sleep(2)
for w in app.windows():
    print("WINDOW:", repr(w.window_text()), w.class_name(), w.rectangle())
    if "Unhid" in w.window_text():
        for c in w.descendants():
            print("   ", c.control_id(), c.class_name(), repr(c.window_text()[:60]), c.is_enabled())
