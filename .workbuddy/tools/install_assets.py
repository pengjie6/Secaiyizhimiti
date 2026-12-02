import os, shutil, sys
from PIL import Image

ROOT = r"D:/unitystudy/project/Unity2022_益智色彩谜题/Unity2022_益智色彩谜题"
OUT = os.path.join(ROOT, ".workbuddy/theme/out")
ASSETS = os.path.join(ROOT, "Assets")

mismatch = []
count = 0
for dp, dn, fn in os.walk(OUT):
    for f in fn:
        sp = os.path.join(dp, f)
        rel = os.path.relpath(sp, OUT)
        dst = os.path.join(ASSETS, rel)
        if not os.path.exists(dst):
            print("MISSING DEST", rel)
            continue
        try:
            a = Image.open(sp).size
            b = Image.open(dst).size
            if a != b:
                mismatch.append((rel, a, b))
        except Exception as e:
            print("ERR", rel, e)
            continue
        shutil.copyfile(sp, dst)
        count += 1

print("copied", count)
for m in mismatch:
    print("SIZE DIFF", m)
