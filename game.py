"""Call tomorrow's flare: visitors forecast by opening an issue, and the GOES satellites decide who was right.

python game.py plays every open forecast issue, scores finished days and rewrites the README.  --offline skips GitHub."""
import datetime as dt, hashlib, json, os, re, subprocess, sys
from pathlib import Path
from web import NOAA, UTC, get

HERE = Path(__file__).parent; STATE = HERE / 'play' / 'game.json'; REPO = 'NAVEEN2422008/NAVEEN2422008'
POINTS = {'Quiet': 2, 'C': 1, 'M': 3, 'X': 10}; BOT = 'Same-again bot'
day = lambda d: f'{d:%d %B}'.lstrip('0')
pts = lambda n: f'{n} point' + ('' if n == 1 else 's')


def gh(*args): return subprocess.run(['gh', *args], check=True, capture_output=True, text=True, encoding='utf8').stdout


def take(state, issues):
    """Record forecasts. Returns (issue number, reply) pairs. A forecast is for the UTC day after the issue was opened."""
    replies = []
    for i in sorted(issues, key=lambda i: i['created_at']):
        m = re.fullmatch(r'forecast: (quiet|c|m|x)', i['title'].strip(), re.I); who = i['user']['login']
        if not m or not re.fullmatch(r'[A-Za-z0-9-]{1,39}', who): continue
        pick = m[1].capitalize(); target = dt.datetime.fromisoformat(i['created_at'].replace('Z', '+00:00')).date() + dt.timedelta(days=1)
        if target.isoformat() in state['results']: replies.append((i['number'], f'Sorry, {day(target)} has already been scored. Please try again for tomorrow.')); continue
        picks = state['picks'].setdefault(target.isoformat(), {}); before = picks.get(who); picks[who] = pick
        name = 'no flare of class C or above' if pick == 'Quiet' else f'an {pick}-class flare' if pick in 'MX' else 'a C-class flare'
        replies.append((i['number'], f"{'Changed' if before else 'Locked in'}: **{name}** as the strongest of {day(target)} (UTC). If you’re right, you score {pts(POINTS[pick])}.\n\nThe satellite’s verdict appears on [the scoreboard](https://github.com/NAVEEN2422008) the morning after. Until midnight UTC you can change your mind by forecasting again."))
    return replies


KINDS = {  # who it is for, and a nudge
    'coder': ('Coders', 'Read the source of this page. My oldest bug is still in it.'),
    'hacker': ('Hackers', 'One of the six project pictures carries more than a picture.'),
    'devops': ('DevOps', 'A robot rebuilds the Sun every day. Does anyone read its logs?'),
    'git': ('Git people', 'A clone doesn’t bring you everything. Take note.'),
    'data': ('Data people', '[noise.csv](play/noise.csv) isn’t noise.'),
    'designer': ('Designers', 'In one year I made almost nothing. That picture isn’t as black as it looks.'),
    'gamer': ('Gamers', 'The telescope’s arrows look switched off. Your thumbs know what to do.'),
    'explorer': ('Explorers', 'Everyone zooms in on the Sun. Look the other way.'),
}
def proof(flag, who): return hashlib.sha256(f'{flag}:{who.lower()}'.encode()).hexdigest()[:12]


def find(state, issues, flags):
    """Check claims for the hidden things. A claim carries the flag itself, or better, a proof only its finder can make."""
    replies = []
    for i in sorted(issues, key=lambda i: i['created_at']):
        m = re.fullmatch(r'found: ([a-z]+) (\S{1,80})', i['title'].strip()); who = i['user']['login']
        if not m or m[1] not in KINDS or not re.fullmatch(r'[A-Za-z0-9-]{1,39}', who): continue
        if m[1] not in flags: raise SystemExit(f'no flag set for {m[1]}')
        if m[2] not in (flags[m[1]], proof(flags[m[1]], who)): replies.append((i['number'], 'Not quite. Check the username in your proof, or [read how claims work](https://github.com/NAVEEN2422008/NAVEEN2422008/blob/main/HUNT.md).')); continue
        got = state['found'].setdefault(m[1], []); new = who not in got; got += [who] * new
        n = sum(who in g for g in state['found'].values()); more = 'That’s all of them. I’d genuinely like to hear from you: naveenkumar.atur@gmail.com' if n == len(KINDS) else f'{len(KINDS) - n} still hidden from you.'
        replies.append((i['number'], f"**You found the secret for {KINDS[m[1]][0].lower() if m[1] != 'devops' else 'DevOps'}.** " + (f'You’re number {len(got)} to find it. ' if new else 'You already had this one. ') + more))
    return replies


def finders(state):
    out = []
    for k, (name, nudge) in KINDS.items():
        g = state['found'].get(k, []); out.append(f'- **{name}:** {nudge}' + (f" [{g[0]}](https://github.com/{g[0]}) found it first" + (f', then {len(g) - 1} more.' if len(g) > 1 else '.') if g else ''))
    return '\n'.join(out) + ('' if any(state['found'].values()) else '\n\nNobody has found one yet.')


def put(s, name, body):
    a, b = f'<!-- {name} -->', f'<!-- /{name} -->'
    if s.count(a) != 1 or s.count(b) != 1: raise SystemExit(f'the README has lost its {name} markers')
    return s[:s.index(a) + len(a)] + '\n' + body + '\n' + s[s.index(b):]


def verdicts(today):
    """Strongest flare of each finished day the satellite covered properly."""
    seen, best = {}, {}
    for p in json.loads(get(f'{NOAA}/xrays-7-day.json')):
        if p['energy'] == '0.1-0.8nm': seen[p['time_tag'][:10]] = seen.get(p['time_tag'][:10], 0) + 1
    for f in json.loads(get(f'{NOAA}/xray-flares-7-day.json')):
        if f.get('max_time') and f.get('max_xrlong') and f['max_xrlong'] > best.get(f['max_time'][:10], (0,))[0]: best[f['max_time'][:10]] = (f['max_xrlong'], f['max_class'])
    out = {}
    for d, n in seen.items():
        if d < today.isoformat() and n >= 1200:
            cls = best.get(d, (0, ''))[1]; out[d] = [cls[0] if cls[:1] in ('C', 'M', 'X') else 'Quiet', cls if cls[:1] in ('C', 'M', 'X') else 'below C']
    return out


def settle(state, found, today):
    for d in sorted(set(found) - set(state['results'])):
        state['results'][d] = found[d]
        for who, pick in state['picks'].pop(d, {}).items():
            s = state['scores'].setdefault(who, [0, 0, 0]); s[1] += 1                # points, forecasts, correct
            if pick == found[d][0]: s[0] += POINTS[pick]; s[2] += 1
    y = (today - dt.timedelta(days=1)).isoformat()
    if y in state['results'] and today.isoformat() not in state['results']: state['picks'].setdefault(today.isoformat(), {})[BOT] = state['results'][y][0]
    for d in [d for d in state['picks'] if d < (today - dt.timedelta(days=8)).isoformat()]: del state['picks'][d]    # satellite gap: nobody scores
    state['results'] = dict(sorted(state['results'].items())[-60:])


def board(state, today):
    tomorrow = today + dt.timedelta(days=1); votes = list(state['picks'].get(tomorrow.isoformat(), {}).values())
    url = lambda k: f'https://github.com/{REPO}/issues/new?title=forecast%3A+{k}&body=Press+the+green+button+to+lock+in+your+forecast.+You+don%27t+need+to+change+anything.'
    say = {'Quiet': 'Quiet: nothing reaches class C', 'C': 'C, a common flare', 'M': 'M, a strong flare', 'X': 'X, one of the biggest'}
    out = ['<p>' + ''.join(f'<a href="{url(k)}"><img src="play/{k}.webp" width="25%" align="top" alt="Forecast {say[k]}. Worth {pts(POINTS[k])}."></a>' for k in POINTS) + '</p>', '']
    out += [f"**Forecasts so far for {day(tomorrow)}:** " + (', '.join(f'{votes.count(k)} for {k}' for k in POINTS if k in votes) + '.' if votes else 'none yet. Be the first.'), '']
    rows = sorted(state['scores'].items(), key=lambda s: (-s[1][0], s[1][1], s[0].lower()))[:8]
    person = lambda w: w if w == BOT else f'[{w}](https://github.com/{w})'
    left = ['| Forecaster | Points | Right |', '| :-- | --: | --: |'] + [f'| {person(w)} | {p} | {c} of {n} |' for w, (p, n, c) in rows]
    out += (left if rows else [f'The scoreboard is empty. Your first rival is the {BOT}, which always guesses that today will match yesterday.']) + ['']
    out.append('**What the Sun really did:** ' + ', '.join(f'{day(dt.date.fromisoformat(d))} {r[1]}' for d, r in list(state['results'].items())[-5:][::-1]) + '.')
    return '\n'.join(out)


def main():
    offline = '--offline' in sys.argv; today = dt.datetime.now(UTC).date()
    state = json.loads(STATE.read_text('utf8')) if STATE.exists() else {'picks': {}, 'results': {}, 'scores': {}}
    issues = [] if offline else [i for i in json.loads(gh('api', f'repos/{REPO}/issues?state=open&per_page=100')) if 'pull_request' not in i]
    state.setdefault('found', {}); replies = take(state, issues) + find(state, issues, json.loads(os.environ.get('FLAGS') or '{}')); settle(state, verdicts(today), today)
    STATE.write_text(json.dumps(state, indent=1) + '\n', 'utf8', newline='\n')
    readme = HERE / 'README.md'; readme.write_text(put(put(readme.read_text('utf8'), 'game', board(state, today)), 'hunt', finders(state)), 'utf8', newline='\n')
    (HERE / 'replies.json').write_text(json.dumps(replies), 'utf8'); print(len(replies), 'plays,', len(state['results']), 'days on record')


def reply():                                            # after the scores are safely saved
    for n, msg in json.loads((HERE / 'replies.json').read_text('utf8')):
        gh('issue', 'comment', str(n), '-R', REPO, '-b', msg); gh('issue', 'close', str(n), '-R', REPO)


if __name__ == '__main__': reply() if '--reply' in sys.argv else main()
