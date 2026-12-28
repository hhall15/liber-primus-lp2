import sys,time,os; sys.stdout.reconfigure(encoding="utf-8")
sys.argv=["x","Maximum"]
exec(open("plant.py",encoding="utf-8").read().split("h = Hider(EXE, 1)")[0])
from pywinauto import Desktop
h=Hider(EXE,1); d=h.dlg
for cid in (1012,1013):
    if d.child_window(control_id=cid).get_check_state(): d.child_window(control_id=cid).click()
d.child_window(control_id=1009).set_edit_text(PW)
h.openfile(1017, os.path.join(PIN,"plant.txt")); h.openfile(1019, os.path.join(PIN,"p17.jpg"))
print("pwcheck:", d.child_window(control_id=1014).window_text(), flush=True)
d.child_window(control_id=1026).wrapper_object().post_message(0x00F5,0,0)  # BM_CLICK, async
for i in range(6):
    time.sleep(1.5)
    for w in Desktop(backend="win32").windows(process=h.app.process):
        if w.is_visible() and w.handle not in (h.dlg_h,h.main_h):
            print(i, repr(w.window_text()), w.class_name(), [c.window_text()[:100] for c in w.descendants() if c.window_text()][:8], flush=True)
h.close()
