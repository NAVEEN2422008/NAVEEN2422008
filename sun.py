"""Builds the pictures on my GitHub profile from the real Sun.

Footage: NASA's Solar Dynamics Observatory. X-ray brightness and flares: NOAA's GOES satellites.
Run: python sun.py [output folder]. Any missing data stops the run, so an old picture is never passed off as new.
"""
import datetime as dt, json, math, sys, tempfile, time, urllib.error, urllib.request
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
SDO, NOAA = 'https://sdo.gsfc.nasa.gov/assets/img', 'https://services.swpc.noaa.gov/json/goes/primary'
W, H, SKY = 1200, 1000, 800          # film size, and where the Sun gives way to the X-ray line
SCALE, TOP, R = 1.5, 378, 406        # footage enlargement, top of the Sun on screen, Sun radius in the footage
WARM, DIM = (255, 236, 205), (196, 170, 138)
UTC = dt.timezone.utc


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (profile picture builder)'})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=40) as r: return r.read()
        except urllib.error.HTTPError as e:
            if e.code < 500 or attempt == 4: raise      # 404 means "not published yet"; the caller decides
            why = e
        except OSError as e:                            # timeouts and dropped connections
            if attempt == 4: raise
            why = e
        print('retrying', url.rsplit('/', 1)[-1], why, flush=True); time.sleep(15 * (attempt + 1))


def font(name, size, **axes):
    f = ImageFont.truetype(str(HERE / 'fonts' / name), size)
    if axes: f.set_variation_by_axes(list(axes.values()))
    return f


def text(size, weight=500): return font('SofiaSansCondensed.ttf', size, wght=weight)


def footage():
    """The newest two full days NASA has published, as (first day, frames)."""
    today = dt.datetime.now(UTC).date()
    for back in range(1, 5):
        days = [today - dt.timedelta(back + 1), today - dt.timedelta(back)]
        try: films = [get(f'{SDO}/dailymov/{d:%Y/%m/%d}/{d:%Y%m%d}_1024_0171.mp4') for d in days]
        except urllib.error.HTTPError as e:
            if e.code != 404: raise
            print('not published yet:', days[1]); continue
        out = []
        for film in films:
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
                p = Path(tmp) / 'day.mp4'; p.write_bytes(film); cap = cv2.VideoCapture(str(p)); day = []
                while True:
                    ok, f = cap.read()
                    if not ok: break
                    day.append(f)
                cap.release()
            if len(day) < 48: raise SystemExit(f'only {len(day)} frames in a day of footage')
            out += [day[round(i * (len(day) - 1) / 47)] for i in range(48)]     # one every half hour
        return days[0], out
    raise SystemExit('no two full days of footage found')


def xrays(start):
    end = start + dt.timedelta(days=2)
    when = lambda s: dt.datetime.fromisoformat(s.replace('Z', '+00:00'))
    pts = [(when(p['time_tag']), p['flux']) for p in json.loads(get(f'{NOAA}/xrays-7-day.json')) if p['energy'] == '0.1-0.8nm' and p['flux'] > 0]
    pts = [((t - start) / (end - start), f) for t, f in pts if start <= t < end]
    if len(pts) < 1000: raise SystemExit(f'only {len(pts)} X-ray readings for the footage')
    flares = [(when(f['max_time']), f['max_class'], f['max_xrlong']) for f in json.loads(get(f'{NOAA}/xray-flares-7-day.json')) if f.get('max_time') and f.get('max_xrlong')]
    flares = [f for f in flares if start <= f[0] < end]
    return np.array(pts), max(flares, key=lambda f: f[2], default=None)


def name_mask():
    f = font('LeagueGothic.ttf', 400, wdth=75); word = 'NAVEENKUMAR'
    l, t, r, b = f.getbbox(word); im = Image.new('L', (r - l, b - t)); ImageDraw.Draw(im).text((-l, -t), word, 255, f)
    w = W - 90; h = round(im.height * w / im.width); m = Image.new('L', (W, SKY)); m.paste(im.resize((w, h), Image.LANCZOS), (45, 392 - h))
    return np.asarray(m, np.float32) / 255


def film(out):
    first, frames = footage(); start = dt.datetime.combine(first, dt.time(), UTC); pts, big = xrays(start)
    print('footage from', first, '| frames', len(frames), '| strongest flare', big and big[1])
    n = len(frames); yy, xx = np.mgrid[0:SKY, 0:W].astype(np.float32)
    dist = np.hypot(xx - W / 2, yy - (TOP + R * SCALE)); disc = np.clip((R * SCALE - dist) / 5 + .5, 0, 1)
    fade = (np.clip((yy - 224) / 110, 0, 1) * np.clip((SKY - 6 - yy) / 170, 0, 1))[..., None]
    letters = name_mask() * (1 - disc) * (.8 + .2 * np.clip((yy - 90) / 300, 0, 1))
    warm = np.array(WARM, np.float32)
    move = np.float32([[SCALE, 0, W / 2 - 512 * SCALE], [0, SCALE, TOP - (512 - R) * SCALE]])
    lo, hi = -7.3, max(-4.6, math.log10(pts[:, 1].max()) + .25); px = lambda t: 45 + t * (W - 145); py = lambda f: 972 - (math.log10(f) - lo) / (hi - lo) * 118
    line = [(px(t), min(py(f), 972)) for t, f in pts]
    big_f, small = text(40, 700), text(34)
    done = []
    for i, f in enumerate(frames):
        f = f[..., ::-1].copy(); f[975:, :560] = 0                                 # NASA's caption; credited in the README instead
        sun = cv2.warpAffine(np.ascontiguousarray(np.rot90(f, -1)), move, (W, SKY), flags=cv2.INTER_CUBIC).astype(np.float32)   # turned so the busy eastern edge is up
        sun = 255 * np.clip((sun - 6) / 235, 0, 1) ** .92 * fade
        t = (i + .5) / n; now = pts[np.abs(pts[:, 0] - t) < .5 / n, 1]; level = math.log10(now.max() if len(now) else pts[:, 1].min())
        glow = .84 + .16 * np.clip((level + 6.6) / 1.6, 0, 1)                       # the name brightens with the real X-ray level
        veil = 1 - np.clip(sun.max(2) / 255, 0, 1) * .85
        img = np.zeros((H, W, 3), np.float32); img[:SKY] = sun + (letters * veil * glow)[..., None] * warm
        im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        for cls, v in (('C', 1e-6), ('M', 1e-5), ('X', 1e-4)):
            if math.log10(v) < hi: y = py(v); d.line([(45, y), (W - 100, y)], (58, 44, 30), 2); d.text((W - 45, y), cls, DIM, small, anchor='rm')
        cut = int(np.searchsorted(pts[:, 0], t)); d.line(line, (110, 78, 38), 2); d.line(line[:max(cut, 2)], (255, 196, 84), 5, joint='curve')
        x, y = line[min(cut, len(line) - 1)]; d.ellipse([x - 9, y - 9, x + 9, y + 9], WARM)
        d.text((45, 806), f'{start + dt.timedelta(days=2) * t:%d %b, %H:00} UTC'.lstrip('0'), WARM, big_f, anchor='ls')
        d.text((W - 45, 806), f'Strongest flare: {big[1]}, {big[0]:%d %b, %H:%M}' if big else 'No flares in these two days', DIM, small, anchor='rs')
        done.append(im)
    k = 6; done = [Image.blend(done[n - k + j], done[j], (j + 1) / (k + 1)) for j in range(k)] + done[k:n - k]   # soft loop
    done[0].save(out / 'sun.webp', save_all=True, append_images=done[1:], duration=95, loop=0, quality=58, method=4)
    peak = min(range(len(done)), key=lambda j: abs((j + .5) / n - ((big[0] - start) / dt.timedelta(days=2) if big else .5)))
    done[peak].save(out / 'still.webp', quality=86, method=6)


BANDS = [  # wavelength, file, project, lines
    ('0304', 'mle', 'Solar flare early warning', 'Tries to warn of a flare before it peaks'),
    ('0193', 'sathya-assist', 'Campus answers', 'Cited from official circulars'),
    ('0171', 'unbound-vit', 'FINRES', 'Spots loans in trouble early'),
    ('0131', 'waste-intelligence', 'Waste sorting', 'Six types, and it asks when unsure'),
    ('0335', 'ctf-agent', 'Security practice agent', 'Runs hacking exercises in a sandbox'),
    ('0211', 'civic-pulse', 'CivicPulse', 'Report a pothole by speaking Tamil'),
]


def bands(out):
    """One whole Sun cut into six strips, each in a different wavelength of light."""
    bh, rad, cx, cy, s = 200, 545, 1120, 600, 545 / 812
    move = np.float32([[s, 0, cx - 1024 * s], [0, s, cy - 1024 * s]])
    for i, (wave, slug, title, line) in enumerate(BANDS):
        im = cv2.imdecode(np.frombuffer(get(f'{SDO}/latest/latest_2048_{wave}.jpg'), np.uint8), cv2.IMREAD_COLOR)
        if im is None or im.shape[0] != 2048: raise SystemExit(f'bad picture for {wave}')
        im = im[..., ::-1].astype(np.float32); floor = np.percentile(im[:200, :200], 95, axis=(0, 1)); im[1950:, :1150] = floor
        im = 255 * np.clip((im - floor - 4) / (250 - floor), 0, 1) ** (.75 if wave == '0335' else 1)
        full = cv2.warpAffine(im, move, (W, bh * 6), flags=cv2.INTER_AREA)
        shade = np.clip((np.arange(W) - 445) / 260, 0, 1)[None, :, None]
        p = Image.fromarray(np.clip(full * shade, 0, 255).astype(np.uint8)[i * bh:(i + 1) * bh]); d = ImageDraw.Draw(p)
        d.text((45, 98), title, WARM, text(66, 800), anchor='ls'); d.text((45, 148), line, DIM, text(37), anchor='ls')
        p.save(out / f'{slug}.webp', quality=88, method=6)


if __name__ == '__main__':
    out = Path(sys.argv[1] if len(sys.argv) > 1 else 'live'); out.mkdir(exist_ok=True)
    bands(out); film(out)
    for f in sorted(out.glob('*.webp')): print(f.name, f.stat().st_size // 1024, 'KB')
