"""Builds everything the profile shows into chip/.  python build.py <folder holding code.json> <answers.json>"""
import json, math, shutil, sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
import chip, microscope, pong
from chip import BLACK, DIM, H, HERE, INK, W, text

FW, FH = 1000, 667
STRIPS = [  # program, title, line
    ('mle', 'Solar flare early warning', 'Tries to warn of a flare before it peaks'), ('Sathya-Assist', 'Campus answers', 'Cited from official circulars'),
    ('unbound_vit', 'FINRES', 'Spots loans in trouble early'), ('waste-intelligence', 'Waste sorting', 'Six types, and it asks when unsure'),
    ('ctf-agent', 'Security practice agent', 'Runs hacking exercises in a sandbox'), ('cit_civic_pluse', 'CivicPulse', 'Report a pothole by speaking Tamil')]


def film(im, ps, out, flags):
    """From the whole chip down to one line of it, then what that line does."""
    first = ps[0]; line = next(s for s in first['spots'] if 'background("blue")' in s[0]); b = first['box']; U = 5
    big = Image.new('RGB', ((b[2] - b[0]) * U, (b[3] - b[1]) * U)); chip.draw_program(ImageDraw.Draw(big), first, [0, 0, big.width - 1, big.height - 1], 'code', U); big = np.asarray(big)
    mips = [im]
    while mips[-1].shape[1] > 1300: mips.append(cv2.resize(mips[-1], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
    cw = chip.mono(line[3]).getlength('0'); cx, cy = line[1] + cw * 11, line[2] + line[3] * .6; n = 58; w0, w1 = W, cw * 27; frames, ms = [], []
    def shot(t):
        w = w0 * (w1 / w0) ** t; q = (w - w1) / (w0 - w1); x, y = cx + (W / 2 - cx) * q, cy + (H / 2 - cy) * q; s = FW / w; lift = 1 + .75 * (1 - t) ** 1.5   # brighter from far away
        k = min(len(mips) - 1, max(0, int(math.log2(max(1, w / FW))))); m = 2 ** k; A = lambda u, ox, oy: np.float32([[s * u, 0, FW / 2 + (ox - x) * s], [0, s * u, FH / 2 + (oy - y) * s]])
        f = cv2.warpAffine(mips[k], A(m, 0, 0), (FW, FH), flags=cv2.INTER_AREA if s * m < 1 else cv2.INTER_LINEAR, borderValue=BLACK)
        if s > .8:
            g = cv2.resize(big, None, fx=s / U, fy=s / U, interpolation=cv2.INTER_AREA) if s < U else big; u = s if s < U else U; M = A(1 / u, b[0], b[1]); g2 = cv2.warpAffine(g, M, (FW, FH), flags=cv2.INTER_LINEAR); a = cv2.warpAffine(np.ones(g.shape[:2], np.float32), M, (FW, FH))[..., None]; f = (f * (1 - a) + g2 * a).astype(np.uint8)
        return Image.fromarray(np.clip(f * lift, 0, 255).astype(np.uint8))
    whole = shot(0)
    frames.append(whole); ms.append(2600)
    for i in range(1, n + 1): t = i / n; frames.append(shot(t * t * (3 - 2 * t))); ms.append(75)
    ms[-1] = 1900; last = frames[-1]; game = pong.draw(pong.START).resize((FW, round(FW * .56)), Image.LANCZOS); full = Image.new('RGB', (FW, FH), (0, 0, 255)); full.paste(game, (0, (FH - game.height) // 2))
    for i in range(1, 8):                               # the blue in that line spills out and becomes the program's screen
        r = (i / 7) ** 2 * 640; m = Image.new('L', (FW, FH)); ImageDraw.Draw(m).rectangle([FW / 2 - r, FH / 2 - r * .667, FW / 2 + r, FH / 2 + r * .667], fill=255); frames.append(Image.composite(full, last, m)); ms.append(60)
    ms[-1] = 2600; frames += [Image.blend(full, whole, v) for v in (.33, .66)] + [whole]; ms += [70, 70, 1000]
    exif = Image.Exif(); exif[0x010E] = 'XOR me with the year of my first program: ' + bytes(c ^ ord('2020'[k % 4]) for k, c in enumerate(flags['hacker'].encode())).hex()
    frames[0].save(out / 'chip.webp', save_all=True, append_images=frames[1:], duration=ms, loop=1, quality=62, method=4, exif=exif); whole.save(out / 'still.webp', quality=88, method=6, exif=exif); return frames


def strips(im, ps, out):
    for name, title, line in STRIPS:
        b = next(p for p in ps if p['name'] == name)['box']; w = min(860, b[2] - b[0]); a = im[b[1] + 60:b[1] + 260, b[0]:b[0] + w].astype(np.float32) * 1.5; a = a * np.clip((np.arange(w) - 60) / 330, 0, 1)[None, :, None]
        c = np.full((200, 1200, 3), BLACK, np.float32); c[:, 1200 - w:] = np.maximum(c[:, 1200 - w:], a); p = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(p)
        d.text((45, 98), title, INK, text(66, 800), anchor='ls', stroke_width=6, stroke_fill=BLACK); d.text((45, 148), line, DIM, text(37), anchor='ls', stroke_width=5, stroke_fill=BLACK); p.save(out / f'{microscope.MAIN[name]}.webp', quality=88, method=6)


def main(scratch, answers):
    flags = json.loads(Path(answers).read_text('utf8')); out = HERE / 'chip'
    if out.exists(): shutil.rmtree(out)
    out.mkdir(); ps, band, names = chip.load(scratch); pins = ''.join(f'{ord(c):08b}' for c in flags['hardware']); ims = {}
    for layer in ('comments', 'age', 'code'): ims[layer] = chip.draw_die(ps, band, names, layer, pins); print('drawn', layer, flush=True)
    ims = {k: ims[k] for k in microscope.LAYERS}; film(ims['code'], ps, out, flags); strips(ims['code'], ps, out); print('film and strips', flush=True)
    print(microscope.build(out / 'scope', ps, ims, flags), 'views of', len(ps), 'programs', flush=True); print('pong: %d pages, %d pictures' % pong.build(out / 'pong', flags))
    (out / 'README.md').write_text(f'Every page here is one view of [my chip](scope/code-0-0-0.md) or one moment in [a game of Pong](pong/start.md). They are made by [these scripts]({microscope.HOME}).\n', 'utf8', newline='\n')
    x1, y1 = chip.DIE[2:]; keep = lambda p: dict(name=p['name'], year=p['year'], lang=p['lang'], files=p['files'], box=p['box'], url=microscope.target(p), main=p['name'] in microscope.MAIN)
    (out / 'programs.json').write_text(json.dumps(dict(programs=[keep(p) for p in ps], cat=dict(box=[x1 - 110, y1 - 100, x1, y1]), pages=dict(doodle=microscope.secret('doodle'), start=microscope.secret('start')))), 'utf8')
    shutil.copy(HERE / 'app/index.html', out / 'index.html'); shutil.copy(HERE / 'fonts/SofiaSansCondensed.ttf', out / 'font.ttf'); (out / '.nojekyll').touch()
    mask = Image.new('L', (900, 120)); ImageDraw.Draw(mask).text((450, 60), flags['data'], 255, text(100, 700), anchor='mm'); ys, xs = np.nonzero(np.asarray(mask) > 128)
    (HERE / 'noise.csv').write_text('x,y\n' + ''.join(f'{xs[i]},{120 - ys[i]}\n' for i in np.random.default_rng(2020).choice(len(xs), 4000, replace=False)), 'utf8', newline='\n')


if __name__ == '__main__': main(*sys.argv[1:])
