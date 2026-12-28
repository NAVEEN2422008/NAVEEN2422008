"""Makes the pictures and the film: python make_media.py <film frames folder> <portfolio-site-v2/public/media/desk>"""
import glob, os, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

frames, desk = sys.argv[1:3]
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "media")
W, H, MS, FADE = 1000, 500, 83, 8
ims = [Image.open(f).convert("RGB").resize((W, H), Image.LANCZOS) for f in sorted(glob.glob(frames + "/*.jpg"))]
ims[0].save(f"{out}/desk.webp", quality=84, method=6)
ims += [Image.blend(ims[-1], ims[0], (i + 1) / (FADE + 1)) for i in range(FADE)]  # night fades back to morning, so the loop has no jump
def card(name):
    im = Image.open(f"{desk}/{name}.webp").convert("RGB")
    im = im.crop((0, 120, 2000, 860)).resize((1600, 592), Image.LANCZOS) if name == "archive" else im.crop((960, 24, 1720, 499) if name == "mle" else (800, 100, 2000, 850)).resize((960, 600), Image.LANCZOS)
    im.save(f"{out}/{name}.webp", quality=82, method=6)
with ThreadPoolExecutor(4) as ex:
    film = ex.submit(lambda: ims[0].save(f"{out}/journey.webp", save_all=True, append_images=ims[1:], duration=MS, loop=0, quality=52, method=4, minimize_size=False))
    list(ex.map(card, ["mle", "sathya-assist", "unbound-vit", "waste-intelligence", "ctf-agent", "cit-civic-pulse", "archive"])); film.result()
print(len(ims), "frames,", round(len(ims) * MS / 1000, 1), "s,", round(os.path.getsize(f"{out}/journey.webp") / 1e6, 2), "MB")
