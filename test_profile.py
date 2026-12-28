import re
import chip, hunt, microscope as ms, pong
issue = lambda n, title, who='ann', at='2026-12-28T10:00:00Z': {'number': n, 'title': title, 'user': {'login': who}, 'created_at': at}

def test_claims():
    f = {k: f'NK{{{k}}}' for k in hunt.KINDS}; got = {}; ok = hunt.proof(f['git'], 'Ann')
    r = hunt.check(got, [issue(1, 'found: git ' + ok), issue(2, 'found: git ' + ok, 'bob'), issue(3, 'found: git NK{git}', 'bob'), issue(4, 'found: magic 1'), issue(5, 'hello'), issue(6, 'found: git NK{git}', 'a](x)')], f)
    assert got == {'git': ['ann', 'bob']} and len(r) == 3 and 'Not quite' in r[1][1]          # a copied proof fails for anyone else
    assert 'found it first, then 1 more.' in hunt.listing(got) and 'Nobody has' in hunt.listing({})
    r = hunt.check(got, [issue(n, f'found: {k} {f[k]}') for n, k in enumerate(f)], f); assert 'all of them' in r[-1][1] and 'already had' in ''.join(m for _, m in r)

def test_secret_buttons():
    k = 0
    for key in ['up', 'up', 'up', 'down', 'down', 'left', 'right', 'left', 'right']: k = ms.step(k, key)
    assert k == 8 and ms.step(3, 'left') == 0 and ms.step(4, 'up') == 1

def test_doodle_sits_in_its_tile():
    x, y = chip.DIE[2] - 94, chip.DIE[3] - 86; assert {(a // ms.T, b // ms.T) for a in (x, x + 86) for b in (y, y + 62)} == {ms.DOODLE}

def test_private_lines_are_hidden():
    for l in ('apiKey: "AIzaSyD1234567890"', 'mail = "a@b.com"', 'call 98765 43210', 'db = "mongodb://u:p@host"', 'password = "hunter22"', 'id = "9f86d081884c7d659a2feaa0c55ad015"', 'pwd = "x"', 'k = "a8Fj3kd9Sk2Lq0Zx7Vb5Nm1Qw4Er"'): assert chip.PRIVATE.search(l), l
    for l in ('playerPaddle.yPosition = mouseY;', 'HAND_CONNECTIONS = [', 'min_hand_detection_confidence=0.7,'): assert not chip.PRIVATE.search(l), l

def test_pong():
    s = pong.START; n = 0
    while not isinstance(s, str):                      # follow the dots
        r, _ = pong.fly(s[1], s[3]); s = pong.tick(s, min((-1, 0, 1), key=lambda m: abs(max(0, min(5, s[4] + m)) + .5 - r))); n += 1
    assert s == 'win' and n < 40; s = pong.START
    while not isinstance(s, str): s = pong.tick(s, -1)
    assert s == 'lose'
