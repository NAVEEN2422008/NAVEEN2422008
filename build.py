"""Builds everything the profile shows into chip/.  python build.py <folder holding code.json> <answers.json>"""
import json, shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import board, chip, microscope, pong
from chip import BLACK, DIM, HERE, INK, text

STRIPS = [  # program, title, line
    ('mle', 'Solar flare early warning', 'Tries to warn of a flare before it peaks'), ('Sathya-Assist', 'Campus answers', 'Cited from official circulars'),
    ('unbound_vit', 'FINRES', 'Spots loans in trouble early'), ('waste-intelligence', 'Waste sorting', 'Six types, and it asks when unsure'),
    ('ctf-agent', 'Security practice agent', 'Runs hacking exercises in a sandbox'), ('cit_civic_pluse', 'CivicPulse', 'Report a pothole by speaking Tamil')]


def strips(im, ps):
    faces = []
    for name, title, line in STRIPS:
        b = next(p for p in ps if p['name'] == name)['box']; w = min(860, b[2] - b[0]); a = im[b[1] + 60:b[1] + 260, b[0]:b[0] + w].astype(np.float32) * 1.5; a = a * np.clip((np.arange(w) - 60) / 330, 0, 1)[None, :, None]
        c = np.full((200, 1200, 3), BLACK, np.float32); c[:, 1200 - w:] = np.maximum(c[:, 1200 - w:], a); p = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(p)
        d.text((45, 98), title, INK, text(66, 800), anchor='ls', stroke_width=6, stroke_fill=BLACK); d.text((45, 148), line, DIM, text(42), anchor='ls', stroke_width=5, stroke_fill=BLACK); faces.append((p, f'{title}. {line}.'))
    return faces


def main(scratch, answers):
    flags = json.loads(Path(answers).read_text('utf8')); out = HERE / 'chip'
    if out.exists(): shutil.rmtree(out)
    out.mkdir(); ps, band, names = chip.load(scratch); pins = ''.join(f'{ord(c):08b}' for c in flags['hardware']); ims = {}
    for layer in ('comments', 'age', 'code'): ims[layer] = chip.draw_die(ps, band, names, layer, pins); print('drawn', layer, flush=True)
    ims = {k: ims[k] for k in microscope.LAYERS}; faces = strips(ims['code'], ps)
    exif = Image.Exif(); exif[0x010E] = 'XOR me with the year of my first program: ' + bytes(c ^ ord('2020'[k % 4]) for k, c in enumerate(flags['hacker'].encode())).hex()
    board.build(out / 'board', ims['code'], faces, exif, flags['maker'][3:-1])
    print(microscope.build(out / 'scope', ps, ims, flags), 'views of', len(ps), 'programs', flush=True); print('pong: %d pages, %d pictures' % pong.build(out / 'pong', flags))
    (out / 'README.md').write_text(f'Every page here is one view of [my chip](scope/code-0-0-0.md) or one moment in [a game of Pong](pong/start.md). They are made by [these scripts]({microscope.HOME}).\n', 'utf8', newline='\n')
    x1, y1 = chip.DIE[2:]; keep = lambda p: dict(name=p['name'], year=p['year'], lang=p['lang'], files=p['files'], box=p['box'], url=microscope.target(p), main=p['name'] in microscope.MAIN)
    (out / 'programs.json').write_text(json.dumps(dict(programs=[keep(p) for p in ps], cat=dict(box=[x1 - 110, y1 - 100, x1, y1]), pages=dict(doodle=microscope.secret('doodle'), start=microscope.secret('start')))), 'utf8')
    shutil.copy(HERE / 'app/index.html', out / 'index.html'); shutil.copy(HERE / 'fonts/SofiaSansCondensed.ttf', out / 'font.ttf'); (out / '.nojekyll').touch()
    mask = Image.new('L', (900, 120)); ImageDraw.Draw(mask).text((450, 60), flags['data'], 255, text(100, 700), anchor='mm'); ys, xs = np.nonzero(np.asarray(mask) > 128)
    (HERE / 'noise.csv').write_text('x,y\n' + ''.join(f'{xs[i]},{120 - ys[i]}\n' for i in np.random.default_rng(2020).choice(len(xs), 4000, replace=False)), 'utf8', newline='\n')


if __name__ == '__main__': main(*sys.argv[1:])
