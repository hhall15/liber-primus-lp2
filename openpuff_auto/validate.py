import sys, time; sys.stdout.reconfigure(encoding="utf-8")
from op import OP
MP3=r"C:\path\to\cicada\archive\iddqd\iddqd-master\2014\05\3301 - Interconnectedness.mp3"
for exe in [r"C:\path\to\cicada\dl_openpuff400\x20130723102540\OpenPuff\OpenPuff.exe",
            r"C:\path\to\cicada\dl_openpuff400\x20140702015717\OpenPuff\OpenPuff.exe",
            r"C:\path\to\cicada\dl_openpuff\x\OpenPuff_release\OpenPuff.exe"]:
    o=OP(exe)
    try:
        print(exe.split("\\")[4], "pw:", o.set_pw("33011033"), "| carrier:", o.set_carriers([MP3]), "| max:", o.set_level("Mp3","Maximum"))
        t=time.time(); ok,msg,files=o.unhide(); print("  ->", ok, round(time.time()-t,1),"s", msg[:200], files)
        for f in files: print("  FILE", f, open(f,'rb').read()[:80])
    finally: o.close()
