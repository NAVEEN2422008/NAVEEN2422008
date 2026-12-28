import datetime as dt, game
new = lambda: {'picks': {}, 'results': {}, 'scores': {}, 'found': {}}
issue = lambda n, title, who='ann', at='2026-12-28T10:00:00Z': {'number': n, 'title': title, 'user': {'login': who}, 'created_at': at}
D = dt.date

def test_forecast_is_for_the_next_day_and_can_change():
    s = new(); r = game.take(s, [issue(1, 'forecast: C'), issue(2, 'Forecast: m', at='2026-12-28T23:59:00Z')])
    assert s['picks'] == {'2026-12-29': {'ann': 'M'}} and 'Locked in' in r[0][1] and 'Changed' in r[1][1]

def test_other_issues_are_left_alone():
    s = new(); assert game.take(s, [issue(1, 'forecast: Z'), issue(2, 'hello'), issue(3, 'forecast: C; rm -rf /'), issue(4, 'forecast: C', who='a](x)')]) == [] and not s['picks']

def test_scores_and_bot():
    s = new(); game.take(s, [issue(1, 'forecast: M'), issue(2, 'forecast: C', 'bob')]); game.settle(s, {'2026-12-29': ['M', 'M1.2']}, D(2026, 12, 30))
    assert s['scores'] == {'ann': [3, 1, 1], 'bob': [0, 1, 0]} and s['picks'] == {'2026-12-30': {game.BOT: 'M'}}
    game.settle(s, {'2026-12-29': ['M', 'M1.2']}, D(2026, 12, 30)); assert s['scores']['ann'] == [3, 1, 1]      # never scored twice

def test_too_late():
    s = new(); s['results']['2026-12-29'] = ['C', 'C1.0']; assert 'already been scored' in game.take(s, [issue(1, 'forecast: C')])[0][1]

def test_board_shows_everything():
    s = new(); assert 'Be the first' in game.board(s, D(2026, 12, 28)); s['scores']['ann'] = [3, 1, 1]; s['picks']['2026-12-29'] = {'ann': 'M', 'bob': 'M'}
    b = game.board(s, D(2026, 12, 28)); assert '2 for M' in b and '[ann](https://github.com/ann) | 3 | 1 of 1' in b

def test_secrets():
    s = new(); f = {'git': 'SUN{x}'}; ok = game.proof('SUN{x}', 'Ann'); r = game.find(s, [issue(1, 'found: git ' + ok), issue(2, 'found: git ' + ok, 'bob'), issue(3, 'found: git SUN{x}', 'bob'), issue(4, 'found: magic 1')], f)
    assert s['found'] == {'git': ['ann', 'bob']} and 'Not quite' in r[1][1] and len(r) == 3          # a copied proof fails for anyone else
    assert '[ann](https://github.com/ann) found it first, then 1 more.' in game.finders(s) and 'Nobody has' in game.finders(new())

def test_secret_button_code():
    import scope
    k = 0
    for key in ['up', 'up', 'up', 'down', 'down', 'left', 'right', 'left', 'right']: k = scope.step(k, key)
    assert k == 8 and scope.step(3, 'left') == 0 and scope.step(4, 'up') == 1

def test_earth_is_where_the_link_is():
    import scope
    w, h = scope.size(2); R = .45 * h * scope.T; e = R / 109.1; x, y = w * scope.T / 2 - 1.42 * R, h * scope.T / 2 + .5 * R
    assert ((x - e) // scope.T, (y - e) // scope.T) == scope.EARTH == ((x + e) // scope.T, (y + e) // scope.T)
