"""A telescope made of linked pages. No server and no JavaScript: every view of the Sun is its own Markdown file,
and every piece of the picture is a link to the next view. Rebuilt daily from NASA and NOAA data by sun.py."""
import datetime as dt, hashlib, json, math, os, re
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np
from PIL import Image, ImageDraw
from sun import DIM, WARM, text
from web import NOAA, SDO, UTC, get

T, VC, VR = 400, 3, 2                                   # tile size; tiles across and down in one view
SITE, PROFILE = 'https://naveenkumar-s.pages.dev/work', 'https://github.com/NAVEEN2422008'
COLOURS = {  # name: wavelength in angstroms, temperature it shows, project page, project
    'red': ('0304', '50,000 °C', 'mle', 'Solar flare early warning'),
    'bronze': ('0193', '1.2 million °C', 'sathya-assist', 'Campus answers'),
    'gold': ('0171', '600,000 °C', 'unbound-vit', 'FINRES'),
    'teal': ('0131', '10 million °C', 'waste-intelligence', 'Waste sorting'),
    'blue': ('0335', '2.5 million °C', 'ctf-agent', 'Security practice agent'),
    'violet': ('0211', '2 million °C', 'cit-civic-pulse', 'CivicPulse'),
}


def sun_now(now):
    """Radius of the Sun in NASA's 4096 px picture, and how far its north pole leans towards us (radians)."""
    d = (now - dt.datetime(2000, 1, 1, 12, tzinfo=UTC)) / dt.timedelta(days=1); g = math.radians((357.529 + .98560028 * d) % 360)
    au = 1.00014 - .01671 * math.cos(g) - .00014 * math.cos(2 * g)
    lam = math.radians((280.459 + .98564736 * d) % 360 + 1.915 * math.sin(g) + .02 * math.sin(2 * g)); node = math.radians(75.76 + .01397 * d / 365.25)
    return 959.63 / au / .6, math.asin(math.sin(lam - node) * math.sin(math.radians(7.25)))


def regions(now, tilt):
    rows = json.loads(get(NOAA.replace('goes/primary', 'solar_regions.json'))); last = max(r['observed_date'] for r in rows); out = []
    age = (now - dt.datetime.fromisoformat(last).replace(tzinfo=UTC)) / dt.timedelta(days=1) - 1   # NOAA gives positions for the end of that day
    for r in rows:
        m = re.fullmatch(r'([NS])(\d\d)([EW])(\d\d)', r['location'] or '')
        if r['observed_date'] != last or not m: continue
        lat = math.radians(int(m[2]) * (1 if m[1] == 'N' else -1)); lon = math.radians(int(m[4]) * (1 if m[3] == 'W' else -1) + 13.2 * age)
        if math.cos(lon) < .12: continue                # turned out of sight
        x, y, z = math.cos(lat) * math.sin(lon), math.sin(lat), math.cos(lat) * math.cos(lon)
        out.append(dict(r, x=x, y=-(y * math.cos(tilt) - z * math.sin(tilt))))
    return out


def bright_spots(im, rad):
    """Six bright places on the disc, well apart: where the projects hide."""
    g = cv2.GaussianBlur(cv2.resize(im, (512, 512), interpolation=cv2.INTER_AREA).max(2).astype(np.float32), (0, 0), 7); r = rad / 8
    yy, xx = np.mgrid[0:512, 0:512]; g[np.hypot(xx - 256, yy - 256) > r * .82] = -1; spots = []
    for _ in COLOURS:
        y, x = np.unravel_index(g.argmax(), g.shape); spots.append(((x - 256) / r, (y - 256) / r)); g[np.hypot(xx - x, yy - y) < r * .34] = -1
    return spots


def picture(wave):
    im = cv2.imdecode(np.frombuffer(get(f'{SDO}/latest/latest_4096_{wave}.jpg'), np.uint8), cv2.IMREAD_COLOR)
    if im is None or im.shape[0] != 4096: raise SystemExit(f'bad picture for {wave}')
    im = im[..., ::-1].astype(np.float32); floor = np.percentile(im[:400, :400], 95, axis=(0, 1)).astype(np.float32); im[3900:, :2300] = floor
    return (255 * np.clip((im - floor - 4) / (250 - floor), 0, 1) ** (.75 if wave == '0335' else 1)).astype(np.uint8)


EARTH = (0, 5)                                          # the tile Earth is on at full zoom
def size(z): return VC << z, VR << z                     # tiles across and down at a zoom level
def clamp(v, lo, hi): return max(lo, min(hi, v))
def page(c, z, x, y):
    w, h = size(z); return f'{c}-{z}-{clamp(x, 0, w - VC)}-{clamp(y, 0, h - VR)}.md'


def draw_level(im, z, rad, regs, spot, title):
    w, h = size(z); W, H = w * T, h * T; R = .45 * H; s = R / rad
    c = cv2.warpAffine(im, np.float32([[s, 0, W / 2 - 2048 * s], [0, s, H / 2 - 2048 * s]]), (W, H), flags=cv2.INTER_AREA if s < .6 else cv2.INTER_LINEAR)
    yy, xx = np.ogrid[0:H, 0:W]; c = (c * np.clip((1.24 - np.hypot(xx - W / 2, yy - H / 2) / R) / .16, 0, 1)[..., None]).astype(np.uint8)
    p = Image.fromarray(c); d = ImageDraw.Draw(p); f = text([30, 32, 34][z], 600)
    at = lambda q: (W / 2 + q[0] * R, H / 2 + q[1] * R)
    for r in regs:
        x, y = at((r['x'], r['y'])); k = [16, 34, 72][z]; d.ellipse([x - k, y - k, x + k, y + k], outline=WARM, width=2)
        left = any(0 < q['x'] - r['x'] < .3 / (z + 1) and abs(q['y'] - r['y']) < .08 for q in regs)   # keep neighbours' numbers apart
        d.text((x - k - 8 if left else x + k + 8, y), str(r['region']), WARM, f, anchor='rm' if left else 'lm', stroke_width=3, stroke_fill=(0, 0, 0))
    e = R / 109.1; x, y = W / 2 - 1.42 * R, H / 2 + .5 * R        # Earth beside the Sun, at its true relative size
    d.ellipse([x - e, y - e, x + e, y + e], (92, 150, 220))
    if z: d.text((x, y + e + 10), 'Earth, to scale', DIM, f, anchor='mt')
    x, y = at(spot); k = [11, 15, 18][z]; d.polygon([(x, y - k), (x + k, y), (x, y + k), (x - k, y)], (255, 255, 255), (0, 0, 0))
    hit = None
    if z == 2:
        tx, ty = int(x // T), int(y // T); bw, bh = 372, 128; x0 = clamp(x - bw / 2, tx * T + 8, (tx + 1) * T - bw - 8); y0 = clamp(y + 30, ty * T + 8, (ty + 1) * T - bh - 8)
        if y0 < y + 20: y0 = max(ty * T + 8, y - bh - 30)
        d.rectangle([x0, y0, x0 + bw, y0 + bh], (12, 9, 6), (255, 255, 255), 2); d.text((x0 + 18, y0 + 56), title, WARM, text(38, 800), anchor='ls'); d.text((x0 + 18, y0 + 103), 'You found it. Open the project', DIM, text(28), anchor='ls')
        hit = (tx, ty)
    return p, hit


def controls(out, thumbs):
    """Buttons, drawn once lit and once dimmed."""
    arrows = {'left': [(-1, 0), (.6, -1), (.6, 1)], 'right': [(1, 0), (-.6, -1), (-.6, 1)], 'up': [(0, -1), (-1, .6), (1, .6)], 'down': [(0, 1), (-1, -.6), (1, -.6)]}
    for on in (1, 0):
        ink = WARM if on else (62, 54, 44)
        for name in (*arrows, 'out', 'in'):
            p = Image.new('RGB', (200, 112), (22, 18, 14)); d = ImageDraw.Draw(p); d.rectangle([0, 0, 199, 111], outline=(0, 0, 0), width=3)
            if name in arrows: d.polygon([(100 + 24 * a, 56 + 24 * b) for a, b in arrows[name]], ink)
            else:
                d.rectangle([74, 51, 126, 61], ink)
                if name == 'in': d.rectangle([95, 30, 105, 82], ink)
            p.save(out / f'b-{name}-{on}.webp', quality=90)
        for c, th in thumbs.items():
            p = Image.new('RGB', (200, 150), (0, 0, 0)); p.paste(th if on else Image.blend(th, Image.new('RGB', th.size), .45), (0, 0)); d = ImageDraw.Draw(p)
            d.text((100, 126), COLOURS[c][1], WARM if on else DIM, text(31, 700 if on else 500), anchor='mm')
            if on: d.rectangle([0, 0, 199, 5], WARM)
            p.save(out / f'c-{c}-{on}.webp', quality=88)


CODE = 'up up down down left right left right'.split()    # you know this one


def secret(name): return hashlib.sha256(f'scope {name}'.encode()).hexdigest()[:10] + '.md'


def step(done, key):
    """How much of the code is right after pressing key, with `done` presses already right."""
    tried = CODE[:done] + [key]
    return next(k for k in range(len(tried), -1, -1) if tried[len(tried) - k:] == CODE[:k])


def panel(c, z, x, y, hits, base='', pages='', done=0):
    """The picture, the steering buttons and the six colours, as one block of linked images."""
    w, h = size(z); link = lambda href, src, alt, wd: (f'<a href="{href}">' if href else '') + f'<img src="{base}{src}" width="{wd}" align="top" alt="{alt}">' + ('</a>' if href else '')
    rows = []
    for j in range(VR):
        row = ''
        for i in range(VC):
            tx, ty = x + i, y + j
            if z == 2 and hits[c] == (tx, ty): href, alt = f'{SITE}/{COLOURS[c][2]}/', f'Open the project {COLOURS[c][3]}'
            elif z == 2 and (tx, ty) == EARTH: href, alt = pages + secret('home'), 'A small blue dot'
            elif z < 2: href, alt = pages + page(c, z + 1, 2 * tx if tx < w // 2 else 2 * tx - 1, 2 * ty if ty < h // 2 else 2 * ty), f'Zoom in here, column {i + 1}, row {j + 1}'
            else: href, alt = pages + page(c, z, tx - 1, ty - (j == 0)), f'Centre here, column {i + 1}, row {j + 1}'
            row += link(href, f'{c}/{z}-{tx}-{ty}.webp', alt, '33.3334%')
        rows.append(row)
    go = {'left': (x - 1, y, x > 0, 'Move left'), 'up': (x, y - 1, y > 0, 'Move up'), 'down': (x, y + 1, y < h - VR, 'Move down'), 'right': (x + 1, y, x < w - VC, 'Move right')}
    quiet = lambda n: pages + (secret('start') if (k := step(done, n)) == len(CODE) else secret(f'code {k}') if k else page(c, 0, 0, 0)) if z == 0 and c == 'gold' else ''
    row = ''.join(link(pages + page(c, z, a, b) if ok else quiet(n), f'b-{n}-{int(ok)}.webp', alt if ok else alt + ' (edge reached)', '16.6667%') for n, (a, b, ok, alt) in go.items())
    row += link(pages + page(c, z - 1, round((x + 1.5) / 2 - 1.5), round((y + 1) / 2 - 1)) if z else '', f'b-out-{int(z > 0)}.webp', 'Zoom out', '16.6667%')
    row += link(pages + page(c, z + 1, round((x + 1.5) * 2 - 1.5), (y + 1) * 2 - 1) if z < 2 else '', f'b-in-{int(z < 2)}.webp', 'Zoom in', '16.6667%')
    rows += [row, ''.join(link(pages + page(k, z, x, y), f'c-{k}-{int(k == c)}.webp', f'See it in {k} light, {COLOURS[k][1]}', '16.6667%') for k in COLOURS)]
    return '<p>' + '<br>'.join(rows) + '</p>'


def words(c, z, x, y, regs, hits, when):
    w, h = size(z); R = .45 * h; seen = [r for r in regs if x <= w / 2 + r['x'] * R < x + VC and y <= h / 2 + r['y'] * R < y + VR]
    out = [f'**{c.capitalize()} light shows gas at about {COLOURS[c][1]}.** You are at zoom {z + 1} of 3. ' + ('Click any part of the picture to go closer.' if z < 2 else 'Click the picture to move there.')]
    tx, ty = hits[c]; near = x <= tx / 2 ** (2 - z) < x + VC and y <= ty / 2 ** (2 - z) < y + VR
    out.append('One of my projects is hidden in this colour. ' + ('It is in this view: look for the white diamond.' if near else 'It is somewhere else on the Sun.') if z < 2 or not near else f'You found **[{COLOURS[c][3]}]({SITE}/{COLOURS[c][2]}/)**. Five more are hidden in the other colours.')
    for r in sorted(seen, key=lambda r: -(r['area'] or 0)):
        area = f"its dark spots cover about {r['area'] / 41.9:.1f} times the face of Earth" if r['area'] else 'its dark spots have faded'
        ch = [f'{k.upper()} {r[k + "_flare_probability"]}%' for k in 'cmx' if r.get(k + '_flare_probability') is not None]
        out.append(f"- **Sunspot group {r['region']}:** {area}." + (f" NOAA’s chance of a flare in a day: {', '.join(ch)}." if ch else ''))
    head, body = out[:2], out[2:]
    return '\n\n'.join(head + ['\n'.join(body)] * bool(body) + [f'[Start again]({page(c, 0, 0, 0)}), or go [back to my profile]({PROFILE}).', f'<sub>Pictures taken {when}. Images courtesy of NASA/SDO and the AIA, EVE, and HMI science teams. Sunspot data from NOAA.</sub>'])


def build(root):
    now = dt.datetime.now(UTC); rad, tilt = sun_now(now); regs = regions(now, tilt); out = root / 'scope'; out.mkdir(exist_ok=True)
    with ThreadPoolExecutor(3) as pool: ims = dict(zip(COLOURS, pool.map(lambda c: picture(COLOURS[c][0]), COLOURS)))
    spots = dict(zip(COLOURS, bright_spots(ims['gold'], rad))); hits, thumbs = {}, {}
    print('Sun radius', round(rad), '| sunspot groups in view', [r['region'] for r in regs])
    for c, im in ims.items():
        (out / c).mkdir(exist_ok=True); jobs = []
        for z in range(3):
            p, hit = draw_level(im, z, rad, regs, spots[c], COLOURS[c][3]); hits[c] = hit or hits.get(c); w, h = size(z)
            jobs += [(p.crop((i * T, j * T, i * T + T, j * T + T)), out / c / f'{z}-{i}-{j}.webp') for i in range(w) for j in range(h)]
        with ThreadPoolExecutor(4) as pool: list(pool.map(lambda j: j[0].save(j[1], quality=72, method=3), jobs))
        thumbs[c] = Image.fromarray(im[1100:2100, 380:2380]).resize((200, 100), Image.LANCZOS)
    controls(out, thumbs); n = 0; when = f'{now:%d %B %Y}'.lstrip('0')
    for c in COLOURS:
        for z in range(3):
            w, h = size(z)
            for x in range(w - VC + 1):
                for y in range(h - VR + 1):
                    (out / page(c, z, x, y)).write_text(panel(c, z, x, y, hits) + '\n\n' + words(c, z, x, y, regs, hits, when) + '\n', encoding='utf8'); n += 1
    for k in range(1, len(CODE)): (out / secret(f'code {k}')).write_text(panel('gold', 0, 0, 0, hits, done=k) + '\n\n' + words('gold', 0, 0, 0, regs, hits, when) + '\n', encoding='utf8')
    flags = json.loads(os.environ.get('FLAGS') or '{}'); claim = lambda kind: f"[Claim it](https://github.com/NAVEEN2422008/NAVEEN2422008/issues/new?title={quote(f'found: {kind} {flags[kind]}')}&body=I+found+it.) and the bot will add you to the list." if kind in flags else ''
    back = f'[Back to the telescope]({page("gold", 0, 0, 0)})'
    (out / secret('home')).write_text(f'<p><img src="gold/2-{EARTH[0]}-{EARTH[1]}.webp" width="100%" alt="Earth, a small blue dot beside the edge of the Sun"></p>\n\n# You found home\n\nThat dot is Earth, drawn at its true size next to the Sun. You, me, and every repository on GitHub are on it.\n\nMost people zoom in on the bright parts. You went and looked at the dark. {claim("explorer")}\n\n{back}.\n', encoding='utf8')
    (out / secret('start')).write_text(f'# +30 lives\n\nUp, up, down, down, left, right, left, right. The buttons looked switched off, and you pressed them anyway.\n\nThere is no B or A on this telescope, so here is a game instead: [play my first one](https://naveenkumar-s.pages.dev/sandbox/p5/Wa9d2Ta4u). {claim("gamer")}\n\n{back}.\n', encoding='utf8')
    (root / 'README.md').write_text(f'These pages and pictures are rebuilt every day by [one script]({PROFILE}/NAVEEN2422008/blob/main/scope.py). [Take the controls](scope/gold-0-0-0.md).\n', encoding='utf8')
    print(n, 'views,', sum(1 for _ in out.rglob('*.webp')), 'pictures,', sum(f.stat().st_size for f in out.rglob('*')) // 1048576, 'MB')


if __name__ == '__main__':
    import sys; from pathlib import Path
    r = Path(sys.argv[1] if len(sys.argv) > 1 else 'live'); r.mkdir(exist_ok=True); build(r)
