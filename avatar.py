"""My profile picture: one letter on a chip, in the blue my first program painted by mistake."""
import sys
from PIL import Image, ImageDraw, ImageFont
from chip import BLACK, GOLD, HERE, INK, mix, mono
N = 1000; im = Image.new('RGB', (N, N), BLACK); d = ImageDraw.Draw(im)
for i in range(9):
    a = 236 + i * 60
    for box in ((a, 92, a + 34, 200), (a, 800, a + 34, 908), (92, a, 200, a + 34), (800, a, 908, a + 34)): d.rectangle(box, GOLD); d.rectangle((box[0], box[1], box[2], box[1] + 8), mix(GOLD, INK, .5))
d.rounded_rectangle((170, 170, 830, 830), 34, (0, 0, 255))
f = ImageFont.truetype(str(HERE / 'fonts/LeagueGothic.ttf'), 660); f.set_variation_by_axes([100]); m = Image.new('L', (N, N)); ImageDraw.Draw(m).text((500, 500), 'N', 255, f, anchor='mm')
im.paste((255, 255, 255), mask=m); d.ellipse((204, 204, 236, 236), (255, 255, 255)); im.resize((500, 500), Image.LANCZOS).save(sys.argv[1])
