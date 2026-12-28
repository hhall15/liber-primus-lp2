import sys,time,os; sys.stdout.reconfigure(encoding="utf-8")
from op import OP, HITS
from pywinauto import Desktop
o=OP(r"C:\path\to\cicada\dl_openpuff400\x20130723102540\OpenPuff\OpenPuff.exe",0)
o.set_pw("33011033"); print(o.set_carriers([os.path.join(HITS,"_plant_in","stego_Maximum.jpg")]), o.set_level("Jpeg","Minimum"), flush=True)
o.dlg.child_window(control_id=1051).wrapper_object().post_message(0x00F5,0,0)
picked=False
for i in range(40):
    time.sleep(1)
    for w in o._popups():
        t=w.window_text()
        if t=="Browse for Folder" and not picked: o._pick_folder(w); picked=True
        elif t and t!="Browse for Folder":
            print(i, repr(t), [(c.class_name(), c.control_id(), c.window_text()[:150]) for c in w.descendants()][:15], flush=True)
            w.capture_as_image().save("report.png"); o.close(); sys.exit()
o.close()
