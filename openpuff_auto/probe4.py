import time, sys, warnings; warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")
from pywinauto import Application
app=Application(backend="win32").connect(path="OpenPuff.exe")
dlg=app.window(title="OpenPuff v4.01 - Data Unhiding")
print("B chk", dlg.child_window(control_id=1042).get_check_state(), "C chk", dlg.child_window(control_id=1043).get_check_state())
dlg.child_window(control_id=1039).set_edit_text("33011033")
time.sleep(.5); print("check:", dlg.child_window(control_id=1044).window_text())
dlg.child_window(control_id=1046).click()
time.sleep(2)
for w in app.windows():
    if w.window_text() and w.class_name()=="#32770":
        print("WINDOW:", repr(w.window_text()))
        for c in w.descendants():
            if c.class_name() in ("Edit","Button","ComboBox","ComboBoxEx32"): print("   ", c.control_id(), c.class_name(), repr(c.window_text()[:60]))
