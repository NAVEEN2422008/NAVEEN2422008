"""Pong with no code running. Every moment the game can ever be in is worked out here, drawn, and saved as a page;
a move is a link to the next page. It is my first program from 2020, bug included."""
import hashlib
from collections import deque
from PIL import Image, ImageDraw
from chip import BLACK, GOLD, INK, text
from microscope import PROFILE, link

STEPS, ROWS, WIN = 4, 7, 3                              # clicks for the ball to cross; rows; returns needed to win
START = (1, 3, 1, 1, 2, 0)                              # ball step, ball row, direction, drift, my paddle's top row, returns
name = lambda s: hashlib.sha256(('pong ' + repr(s)).encode()).hexdigest()[:10] + '.md' if s != START else 'start.md'


def fly(row, drift):
    row += drift
    if row < 0: return -row, -drift
    if row >= ROWS: return 2 * (ROWS - 1) - row, -drift
    return row, drift


def tick(s, move):
    """The next moment after my paddle moves -1, 0 or 1. Returns a state, 'win' or 'lose'."""
    x, row, way, drift, mine, back = s; mine = max(0, min(ROWS - 2, mine + move)); x += way; row, drift = fly(row, drift)
    if x == STEPS:
        if row not in (mine, mine + 1): return 'lose'
        way, back, drift = -1, back + 1, -1 if row == mine else 1
    elif x == 0:
        if back == WIN: return 'win'
        way, drift = 1, [2, -1, 1, -2][(row + 2 * back) % 4]          # the computer never misses until the last ball
    return x, row, way, drift, mine, back


def every():
    seen, todo = {START: 1}, deque([START])              # in the order they are met, so the first picture is the opening
    while todo:
        s = todo.popleft()
        for m in (-1, 0, 1):
            n = tick(s, m)
            if n not in ('win', 'lose') and n not in seen: seen[n] = 1; todo.append(n)
    return seen


def draw(s, white=False):
    x, row, way, drift, mine, back = s; p = Image.new('RGB', (1000, 560), (255, 255, 255) if white else (0, 0, 255)); d = ImageDraw.Draw(p); R = 80
    px = lambda x: 90 + x * 205; py = lambda r: 40 + r * R; d.text((375, 34), 'hi', (0, 0, 0), text(34), anchor='lm')
    other = max(0, min(ROWS - 2, row - (0 if back < WIN else 3 if row > 3 else -2))) if x <= 2 else 2
    for left, top in ((22, other), (948, mine)): d.rectangle([left, top * R + 4, left + 30, top * R + 2 * R - 4], (255, 0, 0), (0, 0, 0), 2)
    if not white:
        nr, _ = fly(row, drift); a, b = (px(x), py(row)), (px(x + way), py(nr)); [d.ellipse([a[0] + (b[0] - a[0]) * t - 4, a[1] + (b[1] - a[1]) * t - 4, a[0] + (b[0] - a[0]) * t + 4, a[1] + (b[1] - a[1]) * t + 4], (150, 170, 255)) for t in (.3, .45, .6, .75)]
        d.ellipse([px(x) - 24, py(row) - 24, px(x) + 24, py(row) + 24], (255, 0, 0), (0, 0, 0), 2)
    return p


def build(out, flags):
    out.mkdir(parents=True, exist_ok=True); states = every(); pics = {}
    for s in states:
        key = (s[0], s[1], s[2], s[3], s[4], s[5] == WIN)
        if key not in pics: pics[key] = f'{len(pics)}.webp'; draw(s).save(out / pics[key], lossless=True, method=4)
    for n, sign in (('up', -1), ('stay', 0), ('down', 1)):
        p = Image.new('RGB', (334, 120), (22, 23, 25)); d = ImageDraw.Draw(p); d.rectangle([0, 0, 333, 119], outline=BLACK, width=3)
        d.polygon([(167 - 30, 60 - sign * 22), (167 + 30, 60 - sign * 22), (167, 60 + sign * 26)], GOLD) if sign else d.text((167, 60), 'stay', INK, text(48, 700), anchor='mm'); p.save(out / f'{n}.webp', quality=90)
    end = {'win': secret_page('win'), 'lose': secret_page('lose')}; to = lambda r: end.get(r) or name(r) if isinstance(r, str) else name(r)
    for s in states:
        pic = pics[(s[0], s[1], s[2], s[3], s[4], s[5] == WIN)]
        body = '<p>' + link(to(tick(s, 0)), pic, 'Pong. Your paddle is on the right.', '100%') + '<br>' + ''.join(link(to(tick(s, m)), f'{n}.webp', f'Paddle {n}', '33.3334%') for n, m in (('up', -1), ('stay', 0), ('down', 1))) + '</p>'
        say = ['You’re the paddle on the right. Each click moves the ball one step along the dots. Return it three times to win.', 'One back. Two to go.', 'Two back. One to go.', 'Three back. Watch the computer.'][s[5]]
        (out / name(s)).write_text(f'{body}\n\n**{say}**\n\n[Start again](start.md), or go [back to my profile]({PROFILE}).\n', 'utf8', newline='\n')
    p = draw(START, white=True); ImageDraw.Draw(p).text((500, 440), flags['designer'], (253, 253, 253), text(64, 700), anchor='mm'); p.save(out / 'white.webp', lossless=True)
    (out / end['win']).write_text(f'<p><a href="start.md"><img src="white.webp" width="100%" alt="The same game of Pong, with a white background at last"></a></p>\n\n# You fixed it\n\nThis is my first program, from July 2020. The comment says `//set background to white`. The next line says `background("blue")`. It stayed blue for six years, until you won.\n\nYou played it across {len(states)} linked pages, with no code running. [Play again](start.md), or go [back to my profile]({PROFILE}).\n', 'utf8', newline='\n')
    (out / end['lose']).write_text(f'<p><a href="start.md"><img src="{pics[(START[0], START[1], START[2], START[3], START[4], False)]}" width="100%" alt="A new game of Pong"></a></p>\n\n# Missed it\n\nThe background stays blue. The dots show where the ball goes next, so move early. [Try again](start.md), or go [back to my profile]({PROFILE}).\n', 'utf8', newline='\n')
    return len(states), len(pics)


def secret_page(which): return hashlib.sha256(f'pong end {which}'.encode()).hexdigest()[:10] + '.md'
