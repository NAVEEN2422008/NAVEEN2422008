# How the hunt works

Ten things are hidden around [my profile](https://github.com/NAVEEN2422008). Each one ends in a flag that looks like `NK{...}`. Everything you need is public, so please don’t attack GitHub or anyone’s account.

**To claim one,** [open an issue](https://github.com/NAVEEN2422008/NAVEEN2422008/issues/new) titled `found: git NK{...}`, using the right word for the secret: `coder`, `hacker`, `devops`, `git`, `hardware`, `maker`, `data`, `designer`, `gamer` or `explorer`. A bot checks it in about a minute and adds you to the list.

**To claim one without spoiling it,** send a proof that only works for you. Put your flag and username in here, then use the result in place of the flag:

```python
import hashlib
flag, username = 'NK{...}', 'your-username'
print(hashlib.sha256(f'{flag}:{username.lower()}'.encode()).hexdigest()[:12])
```
