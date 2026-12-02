import os, re, json, sys

ROOT = r"D:/unitystudy/project/Unity2022_益智色彩谜题/Unity2022_益智色彩谜题"
ASSETS = os.path.join(ROOT, "Assets")

# map guid -> asset path
guid2path = {}
for dirpath, dirnames, filenames in os.walk(ASSETS):
    for f in filenames:
        if f.endswith(".meta"):
            p = os.path.join(dirpath, f)
            try:
                with open(p, "r", encoding="utf-8", errors="ignore") as fh:
                    head = fh.read(400)
            except Exception:
                continue
            m = re.search(r"^guid:\s*([0-9a-f]{32})", head, re.M)
            if m:
                guid2path[m.group(1)] = p[:-5].replace("\\", "/")

def read_guids(path):
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as fh:
            txt = fh.read()
    except Exception:
        return set()
    return set(re.findall(r"guid:\s*([0-9a-f]{32})", txt))

IMG_EXT = (".png", ".jpg", ".jpeg", ".tga", ".psd", ".tif")

def is_texture(p):
    return p.lower().endswith(IMG_EXT)

def is_binary_unity(p):
    # skip unity packages / libraries
    return "/Library/" in p or "/Packages/" in p

# BFS from scenes/prefabs
seeds = sys.argv[1:]
seen = set()
queue = list(seeds)
found_imgs = {}

while queue:
    cur = queue.pop(0)
    if cur in seen: continue
    seen.add(cur)
    if is_binary_unity(cur): continue
    guids = read_guids(cur)
    for g in guids:
        p = guid2path.get(g)
        if not p: continue
        if is_binary_unity(p): continue
        if is_texture(p):
            found_imgs.setdefault(p, set()).add(cur)
        else:
            low = p.lower()
            if low.endswith((".prefab", ".mat", ".asset", ".controller", ".anim", ".unity")) and p not in seen:
                queue.append(p)
        # follow sprite atlases? no

print(json.dumps(sorted(found_imgs.keys()), indent=1))
sys.stderr.write("TOTAL IMGS: %d\n" % len(found_imgs))
sys.stderr.write("VISITED: %d\n" % len(seen))
