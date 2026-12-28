"""A microscope made of linked pages. No server, no JavaScript: every view of the chip is its own Markdown file,
and every piece of the picture links to the next view."""
import hashlib, re
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote
import cv2, numpy as np
from PIL import Image, ImageDraw
from chip import AGE, BLACK, DIE, DIM, GOLD, H, INK, LANG, W, mix, text

T, VC, VR, DEEP = 400, 3, 2, 3                          # tile size; tiles across and down in one view; deepest zoom
PROFILE = 'https://github.com/NAVEEN2422008'; SITE = 'https://naveenkumar-s.pages.dev/work'; HOME = f'{PROFILE}/NAVEEN2422008'
LAYERS = {'code': 'All the code', 'comments': 'Only the comments', 'age': 'Coloured by age'}
MAIN = {'mle': 'mle', 'Sathya-Assist': 'sathya-assist', 'unbound_vit': 'unbound-vit', 'waste-intelligence': 'waste-intelligence', 'ctf-agent': 'ctf-agent', 'cit_civic_pluse': 'cit-civic-pulse'}
CODE = 'up up down down left right left right'.split()    # you know this one
DOODLE = ((DIE[2] - 50) // T, (DIE[3] - 50) // T)         # chip designers sign their work somewhere quiet


def secret(name): return hashlib.sha256(f'chip {name}'.encode()).hexdigest()[:10] + '.md'
def step(done, key):
    """How much of the code is right after pressing key, with `done` presses already right."""
    tried = CODE[:done] + [key]
    return next(k for k in range(len(tried), -1, -1) if tried[len(tried) - k:] == CODE[:k])
def size(z): return VC << z, VR << z
def clamp(v, lo, hi): return max(lo, min(hi, v))
def page(c, z, x, y):
    w, h = size(z); return f'{c}-{z}-{clamp(x, 0, w - VC)}-{clamp(y, 0, h - VR)}.md'
def link(href, src, alt, width): return (f'<a href="{href}">' if href else '') + f'<img src="{src}" width="{width}" align="top" alt="{alt}">' + ('</a>' if href else '')


def at(ps, x, y):
    """The program under a point of the full picture, or the closest one."""
    return min(ps, key=lambda p: (max(p['box'][0] - x, 0, x - p['box'][2])) ** 2 + (max(p['box'][1] - y, 0, y - p['box'][3])) ** 2)
def target(p): return f"{SITE}/{MAIN[p['name']]}/" if p['name'] in MAIN else p['url']


def level(im, z, ps):
    k = 2 ** (DEEP - z); a = im if k == 1 else cv2.resize(im, (W // k, H // k), interpolation=cv2.INTER_AREA)
    p = Image.fromarray(np.clip(a.astype(np.float32) * [1.75, 1.4, 1.12, 1][z], 0, 255).astype(np.uint8)); d = ImageDraw.Draw(p); f = text(26, 700)
    for q in ps:
        b = [v / k for v in q['box']]
        if q['name'] in MAIN: d.rectangle([b[0] - 3, b[1] - 3, b[2] + 3, b[3] + 3], outline=(255, 255, 255), width=[2, 3, 4, 5][z])
        if z == 2 or z == 1 and q['name'] in MAIN:      # names big enough to read at this zoom
            n = q['name']
            while f.getlength(n) > b[2] - b[0] - 12: n = n[:-1]
            d.rectangle([b[0], b[1], b[2], b[1] + 32], mix(BLACK, LANG[q['lang']], .55)); d.text((b[0] + 7, b[1] + 16), n, INK, f, anchor='lm')
    return p


def controls(out, ims):
    arrows = {'left': [(-1, 0), (.6, -1), (.6, 1)], 'right': [(1, 0), (-.6, -1), (-.6, 1)], 'up': [(0, -1), (-1, .6), (1, .6)], 'down': [(0, 1), (-1, -.6), (1, -.6)]}
    for on in (1, 0):
        ink = GOLD if on else (66, 60, 48)
        for name in (*arrows, 'out', 'in'):
            p = Image.new('RGB', (200, 112), (22, 23, 25)); d = ImageDraw.Draw(p); d.rectangle([0, 0, 199, 111], outline=BLACK, width=3)
            if name in arrows: d.polygon([(100 + 24 * a, 56 + 24 * b) for a, b in arrows[name]], ink)
            else:
                d.rectangle([74, 51, 126, 61], ink)
                if name == 'in': d.rectangle([95, 30, 105, 82], ink)
            p.save(out / f'b-{name}-{on}.webp', quality=90)
        for c, im in ims.items():
            p = Image.fromarray(cv2.resize(im[3650:3650 + 390, 450:450 + 1200], (400, 130), interpolation=cv2.INTER_AREA)); p = Image.blend(p, Image.new('RGB', p.size, BLACK), .1 if on else .55); q = Image.new('RGB', (400, 190), BLACK); q.paste(p, (0, 0)); d = ImageDraw.Draw(q)
            d.text((200, 160), LAYERS[c], INK if on else DIM, text(36, 700 if on else 500), anchor='mm')
            if on: d.rectangle([0, 0, 399, 5], GOLD)
            q.save(out / f'c-{c}-{on}.webp', quality=88)


def panel(c, z, x, y, ps, base='', pages='', done=0):
    w, h = size(z); rows = []
    for j in range(VR):
        row = ''
        for i in range(VC):
            tx, ty = x + i, y + j
            if z < DEEP: href, alt = pages + page(c, z + 1, 2 * tx if tx < w // 2 else 2 * tx - 1, 2 * ty), f'Zoom in here, column {i + 1}, row {j + 1}'
            elif (tx, ty) == DOODLE: href, alt = pages + secret('doodle'), 'A scratch on the silicon'
            else: q = at(ps, (tx + .5) * T, (ty + .5) * T); href, alt = target(q), f"Open {q['name'].replace(chr(34), '')}"
            row += link(href, f'{base}{c}/{z}-{tx}-{ty}.webp', alt, '33.3334%')
        rows.append(row)
    quiet = lambda n: pages + (secret('start') if (k := step(done, n)) == len(CODE) else secret(f'code {k}') if k else page(c, 0, 0, 0)) if z == 0 and c == 'code' else ''
    go = {'left': (x - 1, y, x > 0, 'Move left'), 'up': (x, y - 1, y > 0, 'Move up'), 'down': (x, y + 1, y < h - VR, 'Move down'), 'right': (x + 1, y, x < w - VC, 'Move right')}
    row = ''.join(link(pages + page(c, z, a, b) if ok else quiet(n), f'{base}b-{n}-{int(ok)}.webp', alt if ok else alt + ' (edge reached)', '16.6667%') for n, (a, b, ok, alt) in go.items())
    row += link(pages + page(c, z - 1, round((x + 1.5) / 2 - 1.5), round((y + 1) / 2 - 1)) if z else '', f'{base}b-out-{int(z > 0)}.webp', 'Zoom out', '16.6667%')
    row += link(pages + page(c, z + 1, round((x + 1.5) * 2 - 1.5), (y + 1) * 2 - 1) if z < DEEP else '', f'{base}b-in-{int(z < DEEP)}.webp', 'Zoom in', '16.6667%')
    rows += [row, ''.join(link(pages + page(k, z, x, y), f'{base}c-{k}-{int(k == c)}.webp', LAYERS[k], '33.3334%') for k in LAYERS)]
    return '<p>' + '<br>'.join(rows) + '</p>'


def words(c, z, x, y, ps):
    hint = {'code': 'Amber is JavaScript, teal is Python, blue is TypeScript and React, and rust is HTML and CSS.', 'comments': 'Everything is dimmed except what I wrote for people to read.', 'age': 'Violet is 2020. It warms up year by year to pale yellow, which is 2026.'}[c]
    out = [f'**Zoom {z + 1} of {DEEP + 1}.** ' + ('Click the chip to go closer. ' if z < DEEP else 'Click any code to open the program it belongs to. ') + hint]
    if z < 2: out.append('Programs run in date order, from 2020 at the top left to 2026 at the bottom right. My six main projects are outlined in white.')
    else:
        k = T * 2 ** (DEEP - z); a, b, e, f = x * k, y * k, (x + VC) * k, (y + VR) * k
        area = lambda p: max(0, min(p['box'][2], e) - max(p['box'][0], a)) * max(0, min(p['box'][3], f) - max(p['box'][1], b))
        seen = [p for p in sorted(ps, key=area, reverse=True) if area(p) > .02 * (e - a) * (f - b)][:6]
        if seen: out.append('In view:\n\n' + '\n'.join(f"- [{p['name']}]({target(p)}), {p['year']}, {p['lang'] if p['lang'] != 'other languages' else 'mixed code'}" for p in seen))
        else: out.append('No code here, only the edge of the chip.')
    return '\n\n'.join(out + [f'[See the whole chip]({page(c, 0, 0, 0)}), or go [back to my profile]({PROFILE}).'])


def build(out, ps, ims, flags):
    out.mkdir(parents=True, exist_ok=True); n = 0
    for c, im in ims.items():
        (out / c).mkdir(exist_ok=True)
        for z in range(DEEP + 1):
            p = level(im, z, ps); w, h = size(z)
            with ThreadPoolExecutor(6) as pool: list(pool.map(lambda ij: p.crop((ij[0] * T, ij[1] * T, ij[0] * T + T, ij[1] * T + T)).save(out / c / f'{z}-{ij[0]}-{ij[1]}.webp', quality=66, method=4), [(i, j) for i in range(w) for j in range(h)]))
            for x in range(w - VC + 1):
                for y in range(h - VR + 1): (out / page(c, z, x, y)).write_text(panel(c, z, x, y, ps) + '\n\n' + words(c, z, x, y, ps) + '\n', 'utf8', newline='\n'); n += 1
    controls(out, ims)
    for k in range(1, len(CODE)): (out / secret(f'code {k}')).write_text(panel('code', 0, 0, 0, ps, done=k) + '\n\n' + words('code', 0, 0, 0, ps) + '\n', 'utf8', newline='\n')
    claim = lambda kind: f"[Claim it]({HOME}/issues/new?title={quote(f'found: {kind} {flags[kind]}')}&body=I+found+it.) and the bot will add you to the list."
    back = f'[Back to the microscope]({page("code", 0, 0, 0)})'
    (out / secret('doodle')).write_text(f'<p><img src="code/{DEEP}-{DOODLE[0]}-{DOODLE[1]}.webp" width="100%" alt="A small cat etched into the corner of the chip"></p>\n\n# You found the cat\n\nReal chip designers do this. They hide tiny drawings on the silicon, where nobody will ever see them without a microscope. {claim("explorer")}\n\n{back}.\n', 'utf8', newline='\n')
    (out / secret('start')).write_text(f'# +30 lives\n\nUp, up, down, down, left, right, left, right. The buttons looked switched off, and you pressed them anyway.\n\nThere is no B or A on this microscope. {claim("gamer")}\n\n{back}.\n', 'utf8', newline='\n'); return n
