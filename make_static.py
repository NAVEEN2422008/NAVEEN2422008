"""Pictures and pages that never change: the four forecast buttons, and the Sun on seven real days of my life. Run once."""
import json, os, re, urllib.error
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw
from sun import DIM, WARM, text
from web import SDO, get

HERE = Path(__file__).parent; FLAGS = json.loads(os.environ['FLAGS'])
for k, (peak, word, worth) in {'Quiet': (4, 'Quiet', '2 points'), 'C': (26, 'C', '1 point'), 'M': (62, 'M', '3 points'), 'X': (108, 'X', '10 points')}.items():
    p = Image.new('RGB', (300, 270), (22, 18, 14)); d = ImageDraw.Draw(p); d.rectangle([0, 0, 299, 269], outline=(0, 0, 0), width=3)
    xs = np.arange(24, 277); t = (xs - 110) / 1.0; y = np.where(t < 0, np.exp(-(t / 9) ** 2), np.exp(-np.maximum(t, 0) / 42)) * peak + 2.2 * np.sin(xs * .55) * np.sin(xs * .13)
    d.line([(int(x), 134 - float(v)) for x, v in zip(xs, y)], (255, 196, 84), 5, joint='curve')
    d.text((24, 206), word, WARM, text(58, 800), anchor='ls'); d.text((24, 247), worth, DIM, text(32), anchor='ls'); p.save(HERE / 'play' / f'{k}.webp', quality=92)

DAYS = {  # date: what I made that day, where it is, one line about it
    '2020-07-26': ('a game of Pong', 'https://naveenkumar-s.pages.dev/sandbox/p5/Wa9d2Ta4u', 'My first program. The comment said to set the background to white. The next line painted it blue.'),
    '2021-01-14': ('my first phone app', '', 'I called it “My first App”. By the end of the year I had saved 48 more things that run on a phone.'),
    '2022-05-28': ('a 3D city', 'https://github.com/NAVEEN2422008/project-150-3d-city-model', 'A low-poly city you could look around in the browser, in the year I spent on 3D, VR and AR.'),
    '2023-04-27': ('a face filter', 'https://github.com/NAVEEN2422008/project-183-look-me-face-filter', 'My first go at software that finds a face in a camera picture.'),
    '2024-03-29': ('a video chat app', 'https://github.com/NAVEEN2422008/project-218-video-chat-app', 'Two browsers talking to each other, just as the Sun came close to its busiest.'),
    '2025-09-21': ('a hackathon entry', 'https://github.com/NAVEEN2422008/hackthon2025', 'A site for checking whether a certificate is real. I saved only two things that year, because my degree had started.'),
    '2026-09-06': ('a solar flare warning', 'https://github.com/NAVEEN2422008/mle', 'After six years of the Sun being the background, I pointed a project at it.'),
}
archive = json.loads((HERE.parent / 'portfolio-site-v2/src/content/archive_all.json').read_text('utf8')); archive = archive if isinstance(archive, list) else next(v for v in archive.values() if isinstance(v, list))
count = {y: sum(a['year'] == y for a in archive) for y in range(2020, 2027)}
phone21 = sum(a['year'] == 2021 and a['platform'] == 'expo' for a in archive); print('counts', count, '| phone apps in 2021:', phone21)
spots = {x['time-tag']: x['ssn'] for x in json.loads(get('https://services.swpc.noaa.gov/json/solar-cycle/observed-solar-cycle-indices.json'))}
suns = {}
for date in DAYS:
    if not any(a['date'] == date for a in archive): raise SystemExit(f'nothing in the archive on {date}')
    folder = f"{SDO}/browse/{date.replace('-', '/')}/"
    try: names = sorted(set(re.findall(r'\d{8}_\d{6}_2048_0171\.jpg', get(folder).decode('utf8', 'replace'))))
    except urllib.error.HTTPError as e:
        if e.code != 404: raise
        names = []
    if names:
        name = min(names, key=lambda n: abs(int(n[9:15]) - 120000)); raw = get(folder + name)
    else:                                               # NASA's browse folder is missing some days; Helioviewer keeps the same pictures
        hv = 'https://api.helioviewer.org/v2'; name = json.loads(get(f'{hv}/getClosestImage/?date={date}T12:00:00Z&sourceId=10'))['date']
        if name[:10] != date: raise SystemExit(f'no picture of the Sun on {date}, the closest is {name}')
        raw = get(f'{hv}/takeScreenshot/?date={date}T12:00:00Z&imageScale=1.2&layers=%5B10,1,100%5D&events=&eventLabels=false&x0=0&y0=0&width=2048&height=2048&display=true&watermark=false')
    im = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)[..., ::-1].astype(np.float32); print(date, name, im.shape)
    im[1950:, :1150] = 0; suns[date] = (255 * np.clip((im - 6) / 238, 0, 1)).astype(np.uint8)
for date, im in suns.items():
    y = date[:4]; th = cv2.resize(im[60:1988, 60:1988], (170, 170), interpolation=cv2.INTER_AREA)
    for on in (1, 0):
        p = Image.new('RGB', (172, 226)); p.paste(Image.fromarray(th if on else (th * .55).astype(np.uint8)), (1, 6)); d = ImageDraw.Draw(p); d.text((86, 200), y, WARM if on else DIM, text(40, 800 if on else 500), anchor='mm')
        if on: d.rectangle([0, 0, 171, 5], WARM)
        p.save(HERE / 'dial' / f'{y}-{on}.webp', quality=88)
    big = Image.new('RGB', (1200, 860)); soft = np.clip(np.arange(980) / 150, 0, 1)[None, :, None]; big.paste(Image.fromarray((cv2.resize(im, (980, 980), interpolation=cv2.INTER_AREA)[60:920] * soft).astype(np.uint8)), (330, 0)); d = ImageDraw.Draw(big)
    d.text((45, 330), y, WARM, text(190, 800), anchor='ls'); d.text((50, 392), f'{int(date[8:])} {["January", "", "", "April", "May", "", "July", "", "September"][int(date[5:7]) - 1] or "March"}', DIM, text(48), anchor='ls')
    d.text((50, 700), str(count[int(y)]), WARM, text(84, 800), anchor='ls'); d.text((50, 748), 'things I built', DIM, text(38), anchor='ls')
    d.text((50, 560), f'{spots[date[:7]]:.0f}', WARM, text(84, 800), anchor='ls'); d.text((50, 608), 'sunspot number', DIM, text(38), anchor='ls')
    if y == '2025': d.text((50, 828), FLAGS['designer'], (11, 10, 9), text(44, 700), anchor='ls')
    big.save(HERE / 'dial' / f'{y}.webp', quality=86, method=6)
years = [d[:4] for d in DAYS]
dial = lambda now, base='': '<p>' + ''.join(f'<a href="{base}{y}.md"><img src="{base}{y}-{int(now in (None, y))}.webp" width="14.2858%" align="top" alt="The Sun in {y}"></a>' for y in years) + '</p>'
for date, (what, link, line) in DAYS.items():
    y = date[:4]; i = years.index(y); nxt = years[(i + 1) % 7]
    (HERE / 'dial' / f'{y}.md').write_text(f'<p><a href="{nxt}.md"><img src="{y}.webp" width="100%" align="top" alt="The real Sun on {date}, beside the year {y}"></a></p>\n\n{dial(y)}\n\n**This was the Sun on the day I made {f"[{what}]({link})" if link else what}.** {line}\n\nClick the picture to jump to {nxt}, pick a year, or go [back to my profile](https://github.com/NAVEEN2422008).\n\n<sub>Sun image courtesy of NASA/SDO and the AIA, EVE, and HMI science teams. The sunspot number is the monthly average from NOAA.</sub>\n', 'utf8', newline='\n')
mask = Image.new('L', (900, 120)); ImageDraw.Draw(mask).text((450, 60), FLAGS['data'], 255, text(100, 700), anchor='mm'); ys, xs = np.nonzero(np.asarray(mask) > 128)
pick = np.random.default_rng(171).choice(len(xs), 4000, replace=False)
(HERE / 'play' / 'noise.csv').write_text('x,y\n' + ''.join(f'{xs[i]},{120 - ys[i]}\n' for i in pick), 'utf8', newline='\n')
print(dial(None, 'dial/'))
