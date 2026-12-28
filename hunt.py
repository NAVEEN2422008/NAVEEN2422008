"""The robot behind the hunt: checks every open claim, thanks the finder and updates the list in the README.

python hunt.py checks claims, python hunt.py --reply answers them once the list is saved."""
import hashlib, json, os, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).parent; STATE = HERE / 'found.json'; REPO = 'NAVEEN2422008/NAVEEN2422008'
KINDS = {  # who it is for, and a nudge
    'coder': ('Coders', 'Read the source of this page. My oldest bug is still in it.'),
    'hacker': ('Hackers', 'The processor is a picture inside a picture. The inner one remembers something.'),
    'devops': ('DevOps', 'A robot keeps this list. Does anyone read its logs?'),
    'git': ('Git people', 'A clone doesn’t bring you everything. Take note.'),
    'hardware': ('Hardware people', 'Start at the white dot. Some pins are gold, some aren’t.'),
    'maker': ('Makers', 'The power light is spelling a word. Put it in `NK{}`, in capitals.'),
    'data': ('Data people', '[noise.csv](noise.csv) isn’t noise.'),
    'designer': ('Designers', 'Win at Pong. Is that white all the same white?'),
    'gamer': ('Gamers', 'Open the chip and use your arrow keys. Your thumbs know the rest.'),
    'explorer': ('Explorers', 'Chip designers hide drawings where nobody looks. So did I.'),
}


def gh(*args): return subprocess.run(['gh', *args], check=True, capture_output=True, text=True, encoding='utf8').stdout
def proof(flag, who): return hashlib.sha256(f'{flag}:{who.lower()}'.encode()).hexdigest()[:12]


def check(found, issues, flags):
    """Record good claims. Returns (issue number, reply) pairs. A claim carries the flag, or a proof only its finder can make."""
    replies = []
    for i in sorted(issues, key=lambda i: i['created_at']):
        m = re.fullmatch(r'found: ([a-z]+) (\S{1,80})', i['title'].strip()); who = i['user']['login']
        if not m or m[1] not in KINDS or not re.fullmatch(r'[A-Za-z0-9-]{1,39}', who): continue
        if m[2] not in (flags[m[1]], proof(flags[m[1]], who)): replies.append((i['number'], f'Not quite. Check the flag and the username, or [read how claims work](https://github.com/{REPO}/blob/main/HUNT.md).')); continue
        got = found.setdefault(m[1], []); new = who not in got; got += [who] * new; left = len(KINDS) - sum(who in g for g in found.values()); name = KINDS[m[1]][0]
        replies.append((i['number'], f"**You found the one for {name if name in ('DevOps', 'Git people') else name.lower()}.** " + (f'You’re number {len(got)}. ' if new else 'You already had this one. ') + (f'{left} to go.' if left else 'That’s all of them. I’d like to hear from you: naveenkumar.atur@gmail.com')))
    return replies


def listing(found):
    out = []
    for k, (name, nudge) in KINDS.items():
        g = found.get(k, []); out.append(f'- **{name}:** {nudge}' + (f' [{g[0]}](https://github.com/{g[0]}) found it first' + (f', then {len(g) - 1} more.' if len(g) > 1 else '.') if g else ''))
    return '\n'.join(out) + ('' if any(found.values()) else '\n\nNobody has found one yet.')


def main():
    flags = json.loads(os.environ['FLAGS'])
    if set(flags) != set(KINDS): raise SystemExit('the FLAGS secret does not match the list of kinds')
    found = json.loads(STATE.read_text('utf8')) if STATE.exists() else {}
    issues = [] if '--offline' in sys.argv else [i for i in json.loads(gh('api', f'repos/{REPO}/issues?state=open&per_page=100')) if 'pull_request' not in i]
    replies = check(found, issues, flags); STATE.write_text(json.dumps(found, indent=1) + '\n', 'utf8', newline='\n')
    readme = HERE / 'README.md'; s = readme.read_text('utf8'); a, b = '<!-- hunt -->', '<!-- /hunt -->'
    if s.count(a) != 1 or s.count(b) != 1: raise SystemExit('the README has lost its hunt markers')
    readme.write_text(s[:s.index(a) + len(a)] + '\n' + listing(found) + '\n' + s[s.index(b):], 'utf8', newline='\n')
    (HERE / 'replies.json').write_text(json.dumps(replies), 'utf8'); print(len(replies), 'claims checked')


def reply():
    for n, msg in json.loads((HERE / 'replies.json').read_text('utf8')): gh('issue', 'comment', str(n), '-R', REPO, '-b', msg); gh('issue', 'close', str(n), '-R', REPO)


if __name__ == '__main__': reply() if '--reply' in sys.argv else main()
