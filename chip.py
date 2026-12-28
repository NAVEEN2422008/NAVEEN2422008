"""Draws my code as a microchip: one block per program, oldest at the top left, newest at the bottom right.
Seen whole it is a die. Zoomed in, the wiring is the code itself. Run on my computer when there is new code."""
import json, re
from functools import lru_cache
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
W, H = 9600, 6400                                        # the whole picture at full zoom
DIE, RING, GAP = (300, 300, 9300, 6100), 150, 26
INK, DIM, GOLD, BLACK = (236, 231, 218), (142, 136, 122), (227, 176, 75), (10, 12, 14)
LANG = {'JavaScript': (232, 164, 62), 'Python': (52, 176, 146), 'TypeScript and React': (88, 146, 232), 'HTML and CSS': (222, 98, 72), 'other languages': (164, 142, 196)}
AGE = {2020: (96, 74, 190), 2021: (150, 70, 186), 2022: (204, 70, 150), 2023: (232, 88, 100), 2024: (244, 126, 62), 2025: (250, 176, 52), 2026: (252, 236, 130)}
EXT = {'py': 'Python', 'ipynb': 'Python', 'js': 'JavaScript', 'jsx': 'TypeScript and React', 'ts': 'TypeScript and React', 'tsx': 'TypeScript and React', 'html': 'HTML and CSS', 'css': 'HTML and CSS'}
TOKEN = re.compile(r'(?P<c>//.*|/\*.*|(?<![\w"\'&])#(?![0-9a-fA-F]{3,8}\b).*|<!--.*|^\s*\*.*)|(?P<s>"[^"]*"|\'[^\']*\'|`[^`]*`)|(?P<k>\b(?:function|var|let|const|if|else|for|while|return|class|def|import|from|export|default|new|async|await|try|except|catch|with|as|in|not|and|or|None|True|False|true|false|null|this|self)\b)|(?P<w>[\w.]+)|(?P<o>[^\s\w]+)')
PRIVATE = re.compile(r'AIza|eyJ[\w-]{15}|gh[pousr]_|(?i:passw|secret|token|api.?key|appid|credential|mongodb|private.?key|phone|whatsapp|address)|[\w.+-]+@[\w-]+\.\w|://[^/\s"]*:[^/\s"]*@|\d[\d\s-]{8,}\d|\b[0-9a-fA-F]{24,}\b|(?i:\bpwd\b|bearer|\bsk-\w|AKIA|\bkey["\']?\s*[:=]\s*["\'][^"\'_ ]{16,}["\'])|(?=[A-Za-z0-9+/_-]*[A-Z])(?=[A-Za-z0-9+/_-]*[a-z])(?=[A-Za-z0-9+/_-]*\d)[A-Za-z0-9+/_-]{28,}')
SKIPFILE = re.compile(r'(?i)member|team|contact|seed|student|people|faculty|config|\.env|test|attendance|\.ya?ml$')


@lru_cache(None)
def mono(size):
    f = ImageFont.truetype(str(HERE / 'fonts/JetBrainsMono.ttf'), size); f.set_variation_by_axes([500]); return f


@lru_cache(None)
def text(size, weight=500):
    f = ImageFont.truetype(str(HERE / 'fonts/SofiaSansCondensed.ttf'), size); f.set_variation_by_axes([weight]); return f


def programs(code, sketches, archive):
    """Every program with its date, language and code; anything that looks private is left out."""
    out = []; by = {a['url'].split('/')[-1]: a for a in archive if a.get('url')}
    for name, files in [*code.items(), *sketches.items()]:
        a = by.get(name)
        if not a or name == '1Hg9QbbwA': continue
        files = [(p, t) for p, t in files or [] if not SKIPFILE.search(p) and t.strip()]
        if not files: continue
        size = {}
        for p, t in files: k = EXT.get(p.rsplit('.', 1)[-1].lower(), 'other languages'); size[k] = size.get(k, 0) + len(t)
        lang = max(size, key=size.get)
        if lang == 'HTML and CSS' and sum(size.values()) - size[lang] > .25 * size[lang]: lang = max((k for k in size if k != lang), key=size.get)
        files.sort(key=lambda f: (EXT.get(f[0].rsplit('.', 1)[-1].lower()) != lang, -min(len(f[1]), 6000)))
        lines = []
        for p, t in files:
            for l in t.split('\n'):
                l = l.replace('\t', '  ').rstrip()
                if l: lines.append(re.sub(r'\S', '█', l) if PRIVATE.search(l) else l)
            if len(lines) > 4000: break
        out.append(dict(name=a['title'], date=a['date'], year=a['year'], url=a['url'], lang=lang, files=len(files), size=sum(size.values()), lines=lines))
    return sorted(out, key=lambda p: (p['year'], p['date'], p['name'] != 'class 1 pong game', p['name']))


def strips(items, box):
    """Rows of blocks in date order, each block as close to square as the row allows."""
    x0, y0, x1, y1 = box; wt = [min(max(i['size'], 900), 260000) ** .4 for i in items]; k = (x1 - x0) * (y1 - y0) / sum(wt); rows, row = [], []
    score = lambda r: sum(max(a := (sum(wt[i] for i in r) * k / (x1 - x0)) ** 2 / (wt[j] * k), 1 / a) for j in r) / len(r)
    for i in range(len(items)):
        if row and score(row + [i]) > score(row): rows.append(row); row = []
        row.append(i)
    rows.append(row); y = y0
    for r in rows:
        h = sum(wt[i] for i in r) * k / (x1 - x0); x = x0
        for i in r: w = wt[i] * k / h; items[i]['box'] = [round(v) for v in (x + GAP / 2, y + GAP / 2, x + w - GAP / 2, y + h - GAP / 2)]; x += w
        y += h


def floorplan(ps):
    x0, y0, x1, y1 = (DIE[0] + RING, DIE[1] + RING, DIE[2] - RING, DIE[3] - RING); band = 880; mid = (y0 + y1) // 2
    total = sum(min(max(p['size'], 900), 260000) ** .4 for p in ps); s = 0
    for n, p in enumerate(ps):
        s += min(max(p['size'], 900), 260000) ** .4
        if s > total / 2: break
    strips(ps[:n], (x0, y0, x1, mid - band // 2)); strips(ps[n:], (x0, mid + band // 2, x1, y1)); return (x0, mid - band // 2, x1, mid + band // 2)


def colour(p, layer): return AGE[p['year']] if layer == 'age' else LANG[p['lang']]
def mix(a, b, t): return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def draw_program(d, p, box, layer, unit=1):
    """The code of one program, set in columns to fill its block."""
    x0, y0, x1, y1 = box; base = colour(p, layer); quiet = layer == 'comments'; bg = mix(BLACK, base, .1 if quiet else .24)
    d.rectangle(box, bg, mix(BLACK, base, .5), 2 * unit); head = 34 * unit; pad = 12 * unit; d.rectangle([x0, y0, x1, y0 + head], mix(BLACK, base, .25 if quiet else .62))
    f = mono(20 * unit); room = int((x1 - x0 - 2 * pad) / f.getlength('0')); d.text((x0 + pad, y0 + head / 2), p['name'][:room], INK, f, anchor='lm')
    w, h = x1 - x0 - 2 * pad, y1 - y0 - head - 2 * pad
    for s in range(34, 13, -1):                         # the largest type that shows the whole program, down to a readable minimum
        cw, lh = mono(s * unit).getlength('0'), round(s * 1.22) * unit; wide = max(24, min(76, max(map(len, p['lines'])))); cols = max(1, int((w + 2 * cw) // ((wide + 2) * cw))); rows = int(h // lh)
        if cols * rows >= len(p['lines']) and wide * cw <= w: break
    f = mono(s * unit); per = w / cols; fit = max(4, int(per / cw) - (cols > 1) * 2)
    tone = {'c': INK, 's': mix(base, INK, .45), 'k': mix(base, INK, .15), 'w': mix(bg, base, .82), 'o': mix(bg, base, .55)}
    if quiet: tone = {k: mix(BLACK, base, .3) for k in tone} | {'c': INK}
    spots = []
    for i, l in enumerate(p['lines'][:cols * rows]):
        x, y = x0 + pad + (i // rows) * per, y0 + head + pad + (i % rows) * lh; l = l[:fit]; spots.append((l, x, y, s * unit))
        if '█' in l: d.rectangle([x + (len(l) - len(l.lstrip())) * cw, y + 2 * unit, x + len(l) * cw, y + lh - 2 * unit], mix(BLACK, bg, .45)); continue
        for m in TOKEN.finditer(l): d.text((x + m.start() * cw, y), m[0], tone[m.lastgroup], f)
    return spots


CAT = ['X.........X', 'XX.......XX', 'XXXXXXXXXXX', 'XX.XXXXX.XX', 'XXXXX.XXXXX', 'XXXX...XXXX', '.XXXXXXXXX.', '..XXXXXXX..']


def draw_die(ps, band, names, layer, pins):
    im = Image.new('RGB', (W, H), BLACK); d = ImageDraw.Draw(im); x0, y0, x1, y1 = DIE
    d.rectangle(DIE, (34, 27, 17)); [d.line([x0, y, x1, y], (74, 56, 30), 2) for y in range(y0 + 4, y1, 9)]
    d.rectangle([x0, y0, x1, y0 + RING - 16], (24, 21, 17)); d.rectangle([x0, y1 - RING + 16, x1, y1], (24, 21, 17)); d.rectangle([x0, y0, x0 + RING - 16, y1], (24, 21, 17)); d.rectangle([x1 - RING + 16, y0, x1, y1], (24, 21, 17))
    n = len(pins); step = (x1 - x0 - 2 * RING) / n; shine = mix(GOLD, INK, .25)
    for i in range(n):
        x = x0 + RING + (i + .5) * step
        for y, on in ((y0 + 62, pins[i] == '1'), (y1 - 62, True)): d.rectangle([x - 27, y - 38, x + 27, y + 38], GOLD if on else (62, 50, 30)); d.rectangle([x - 27, y - 38, x + 27, y - 26], shine if on else (74, 60, 36))
    m = round((y1 - y0 - 2 * RING) / step)
    for i in range(m):
        y = y0 + RING + (i + .5) * (y1 - y0 - 2 * RING) / m
        for x in (x0 + 62, x1 - 62): d.rectangle([x - 38, y - 27, x + 38, y + 27], GOLD); d.rectangle([x - 38, y - 27, x + 38, y - 17], shine)
    d.ellipse([x0 + 40, y0 + 40, x0 + 96, y0 + 96], INK)  # pin 1 starts here
    for j, r in enumerate(CAT): [d.rectangle([x1 - 94 + i * 8, y1 - 86 + j * 8, x1 - 88 + i * 8, y1 - 80 + j * 8], (188, 150, 72)) for i, c in enumerate(r) if c == 'X']
    # my name, etched out of the names of everything I have made
    bx0, by0, bx1, by1 = band; bw, bh = bx1 - bx0, by1 - by0; plate = Image.new('RGB', (bw, bh), (21, 20, 18)); q = ImageDraw.Draw(plate); f = mono(17); text = '  '.join(names); per = int(bw / f.getlength('0'))
    for r in range(bh // 20 + 1): s = (r * per) % len(text); q.text((0, r * 20), (text[s:] + '  ' + text * 3)[:per], (176, 168, 148), f)
    big = ImageFont.truetype(str(HERE / 'fonts/LeagueGothic.ttf'), 100); big.set_variation_by_axes([100]); l, t, r, b = big.getbbox('NAVEENKUMAR'); s = 780 / (b - t); big = ImageFont.truetype(str(HERE / 'fonts/LeagueGothic.ttf'), int(100 * s)); big.set_variation_by_axes([100])
    word = Image.new('L', (int(big.getlength('NAVEENKUMAR')) + 40, bh)); ImageDraw.Draw(word).text((20, bh / 2), 'NAVEENKUMAR', 255, big, anchor='lm'); word = word.crop(word.getbbox()); word = word.resize((bw - 240, 780), Image.LANCZOS)
    mask = Image.new('L', (bw, bh)); mask.paste(word, (120, (bh - 780) // 2)); a = np.asarray(mask)[..., None] / 255
    metal = np.asarray(plate).astype(np.float32) * .62 + np.array(INK) * .52; ground = np.asarray(plate).astype(np.float32) * .3; im.paste(Image.fromarray(np.clip(metal * a + ground * (1 - a), 0, 255).astype(np.uint8)), (bx0, by0))
    for p in ps: p['spots'] = draw_program(d, p, p['box'], layer)
    a = np.asarray(im).astype(np.float32); yy, xx = np.ogrid[0:H, 0:W]
    sheen = (1 + .22 * np.sin(xx / 1500 + yy / 900) * np.cos(yy / 2100 - xx / 3100)).astype(np.float32)[..., None]; return np.clip(a * sheen, 0, 255).astype(np.uint8)


def load(scratch):
    archive = json.loads((HERE.parent / 'portfolio-site-v2/src/content/archive_all.json').read_text('utf8')); archive = archive if isinstance(archive, list) else next(v for v in archive.values() if isinstance(v, list))
    sk = {s['_id']: [(f['name'], f.get('content') or '') for f in s['files'] if f['name'].endswith('.js') and not re.match(r'p5|matter', f['name'])] for s in json.loads((HERE.parent / 'portfolio-archive/p5js/projects.json').read_text('utf8'))['projects']}
    ps = programs(json.loads((Path(scratch) / 'code.json').read_text('utf8')), sk, archive); return ps, floorplan(ps), [a['title'] for a in sorted(archive, key=lambda a: a['date'] or '') if '1Hg9QbbwA' not in a['id']]
