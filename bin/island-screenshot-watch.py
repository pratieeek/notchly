#!/usr/bin/env python3
import os,time,subprocess
dirs=[os.path.expanduser("~/Pictures/Screenshots"),os.path.expanduser("~/Pictures")]
seen=set()
for d in dirs:
    try: seen.update(os.path.join(d,f) for f in os.listdir(d))
    except: pass
while True:
    time.sleep(3)
    for d in dirs:
        try: files=os.listdir(d)
        except: continue
        for f in files:
            p=os.path.join(d,f)
            if p not in seen:
                seen.add(p)
                if f.lower().endswith((".png",".jpg",".jpeg")) and ("screenshot" in f.lower() or "Screenshot" in d):
                    subprocess.run([os.path.expanduser("~/.local/bin/island-toast"),f"📸 Screenshot saved: {f}"])
