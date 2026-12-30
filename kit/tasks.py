"""Four long tasks of different kinds, each with exactly one right answer, calculated here and not typed in.   python3 tasks.py prints and checks them."""
import itertools, random, re

STEPS = 140      # 40 were done in four seconds by Opus at medium


def multiply():
    a, b, c, d = 819273645, 546372918, 90417, 73519       # the task of the first series
    return ('Multiply %d by %d, digit by digit, then multiply the result by %d, then that by %d.' % (a, b, c, d), str(a * b * c * d))


def walk():
    rng, x, y, to, moves = random.Random(4), 0, 0, 0, []
    for i in range(STEPS):
        if i % 2:
            turn = rng.choice(('turn left', 'turn right', 'turn around'))
            to = (to + {'turn left': 3, 'turn right': 1, 'turn around': 2}[turn]) % 4
            moves.append(turn)
        else:
            n = rng.randint(2, 19)
            x, y = x + (0, n, 0, -n)[to], y + (n, 0, -n, 0)[to]
            moves.append('go %d' % n)
    return ('You stand on a grid at 0,0 and look north. North makes the second number bigger, east the first one. Follow these %d steps, one after the other: %s. '
            'Where do you stand at the end?' % (STEPS, ', '.join(moves)), '%d,%d' % (x, y))


def seats():
    """Eight people. The first version (seven people, 19 easy rules) was solved in four seconds by Opus at medium."""
    names = ('Ada', 'Ben', 'Cleo', 'Dan', 'Eva', 'Finn', 'Gil', 'Hana')
    rng = random.Random(3)
    true = list(names)
    rng.shuffle(true)
    at = {n: i for i, n in enumerate(true)}
    pool = []
    for p, q in itertools.combinations(names, 2):          # only how many sit between two people: no rule says left or right, or a seat
        d = abs(at[p] - at[q])
        if d > 1:
            pool.append(('Exactly %d %s between %s and %s' % (d - 1, 'person sits' if d == 2 else 'people sit', p, q), lambda s, p=p, q=q, d=d: abs(s[p] - s[q]) == d))
        for r in names:
            if r not in (p, q) and min(at[p], at[q]) < at[r] < max(at[p], at[q]):
                pool.append(('%s sits somewhere between %s and %s' % (r, p, q), lambda s, p=p, q=q, r=r: min(s[p], s[q]) < s[r] < max(s[p], s[q])))
    a, b = sorted(rng.sample(names, 2), key=at.get)
    last = ('%s sits further left than %s' % (a, b), lambda s: s[a] < s[b])     # without it, the mirror image fits too
    rng.shuffle(pool)
    every = [{n: i for i, n in enumerate(o)} for o in itertools.permutations(names)]
    rules, left = [last], [s for s in every if last[1](s)]
    for rule in pool:
        rest = [s for s in left if rule[1](s)]
        if len(rest) < len(left):
            left, rules = rest, rules + [rule]
        if len(left) == 1:
            break
    assert left == [at]
    for rule in rules[:]:                                  # no rule too many
        fewer = [r for r in rules if r is not rule]
        if sum(all(f(s) for _, f in fewer) for s in every) == 1:
            rules = fewer
    rng.shuffle(rules)
    return ('Eight people sit in a row, seats 1 to 8 from left to right: %s. %s. Who sits where? Write the eight names from seat 1 to seat 8.'
            % (', '.join(names), '. '.join(r for r, _ in rules)), ','.join(true))


def route():
    towns, rng = 'ABCDEFG', random.Random(8)
    far = {frozenset(p): rng.randint(11, 60) for p in itertools.combinations(towns, 2)}
    length = lambda p: sum(far[frozenset(q)] for q in zip(p, p[1:]))
    best = sorted((length('A' + ''.join(p) + 'A'), p) for p in itertools.permutations(towns[1:]))
    text = ', '.join('%s-%s %d' % (*sorted(k), v) for k, v in sorted(far.items(), key=lambda q: sorted(q[0])))
    return ('A van starts in town A, visits the towns B, C, D, E, F and G once each, and comes back to A. Distances in km: %s. '
            'How long is the shortest round trip, in km?' % text, str(best[0][0]))


NAMES = ('multiply', 'walk', 'seats', 'route')
TASKS = {n: globals()[n]() for n in NAMES}


def correct(name, said):
    """said: what stands behind RESULT. Commas and spaces inside numbers, stars and a full stop do not matter."""
    right = TASKS[name][1]
    if name == 'seats':
        return re.findall(r'Ada|Ben|Cleo|Dan|Eva|Finn|Gil|Hana', said) == right.split(',')
    line = said.strip().split('\n')[0].replace('−', '-')                 # the right answer may stand anywhere in the line: "RESULT: 7 times 8 is 56. The puzzle ends at (66, 9)"
    if name == 'walk':
        return bool(re.search(r'(?<![\d-])%s\D{1,20}(?<!-)%s(?!\d)' % tuple(right.split(',')), line))
    if name == 'route':
        return bool(re.search(r'(?<!\d)%s(?!\d)' % right, line))
    return right in re.sub(r'[\s,.\'’_*]', '', line)

if __name__ == '__main__':
    for n in NAMES:
        print(n, *TASKS[n], sep='\n   ')
        assert correct(n, TASKS[n][1])
