import time, sys, warnings; warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")
from pywinauto import Application, Desktop
app=Application(backend="win32").connect(path="OpenPuff.exe")
op=app.window(title="Open", class_name="#32770")
for c in op.descendants():
    if c.class_name() in ("Edit","Button","ComboBox","ComboBoxEx32"): print("   ", c.control_id(), c.class_name(), repr(c.window_text()[:60]))
mp3=r"C:\path\to\cicada\archive\iddqd\iddqd-master\2014\05\3301 - Interconnectedness.mp3"
op.child_window(control_id=1148, class_name="ComboBoxEx32").child_window(class_name="Edit").set_edit_text(mp3)
op.child_window(control_id=1, class_name="Button").click()
time.sleep(2)
dlg=app.window(title="OpenPuff v4.01 - Data Unhiding")
lv=dlg.child_window(control_id=1045).wrapper_object()
print("items", lv.item_count(), [lv.get_item(i).text() for i in range(lv.item_count())], dlg.child_window(control_id=1048).window_text())
tree=dlg.child_window(control_id=1049).wrapper_object()
mp=[r for r in tree.roots() if r.text().startswith("Mp3")][0]; mp.expand()
for ch in mp.children(): print(ch.text(), ch.image_index(), ch.state())
