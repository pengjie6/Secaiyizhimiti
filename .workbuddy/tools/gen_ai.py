import json, os, time, urllib.parse, urllib.request, io

ROOT = r"D:/unitystudy/project/Unity2022_益智色彩谜题/Unity2022_益智色彩谜题"
OUT = os.path.join(ROOT, ".workbuddy/theme/ai")
os.makedirs(OUT, exist_ok=True)

STYLE = (", handmade clay craft style, soft matte plasticine texture, warm cream and terracotta palette "
         "with mustard and sage accents, paper cut layers, soft studio lighting, cozy, clean, "
         "no text, no letters, no words, no watermark")

JOBS = [
    ("loading_bg", 768, 1366,
     "vertical mobile game loading screen background, top view of a cozy clay workshop table, "
     "scattered handmade clay blocks hammers and little stars, cream paper surface, terracotta and mustard accents, "
     "large empty space in the middle, soft vignette" + STYLE),
    ("menu_bg", 720, 1280,
     "vertical background of a warm cream plaster wall with subtle handmade paper grain, "
     "soft terracotta arch shapes and thin clay borders at the edges, very minimal, evenly lit, large empty center" + STYLE),
    ("map2_bg", 720, 1280,
     "vertical clay diorama backdrop of a cozy kitchen shelf with pastel clay jars and fruit, "
     "warm cream and terracotta, soft focus background, plenty of empty space" + STYLE),
    ("map3_bg", 720, 1024,
     "vertical clay diorama backdrop of a soft garden with rounded clay hills, little trees and mushrooms, "
     "sage green and cream, dreamy soft light, empty sky space at top" + STYLE),
    ("explore_bg", 768, 1024,
     "vertical clay craft studio background, wooden shelf with colorful handmade clay blocks and tools, "
     "warm cream wall, soft shadows, calm and cozy" + STYLE),
    ("theme2", 896, 512,
     "cute handmade clay toy house with little clouds on a cream background, centered composition, "
     "terracotta roof, mustard door" + STYLE),
    ("theme3", 896, 512,
     "cute handmade clay garden scene with mushrooms, small trees and a pond, centered composition, "
     "sage green, cream and coral" + STYLE),
]

def fetch(name, w, h, prompt, seed):
    url = ("https://image.pollinations.ai/prompt/" + urllib.parse.quote(prompt, safe="")
           + f"?width={w}&height={h}&nologo=true&seed={seed}")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read()

for i, (name, w, h, prompt) in enumerate(JOBS):
    path = os.path.join(OUT, name + ".jpg")
    if os.path.exists(path) and os.path.getsize(path) > 20000:
        print("skip", name, flush=True); continue
    for attempt in range(20):
        try:
            data = fetch(name, w, h, prompt, 1234 + i * 77)
            if len(data) > 20000:
                open(path, "wb").write(data)
                print("ok", name, len(data), flush=True)
                break
            else:
                print("small", name, data[:200], flush=True)
        except Exception as e:
            print("err", name, attempt, e, flush=True)
        time.sleep(50)
    time.sleep(48)
print("DONE", flush=True)
