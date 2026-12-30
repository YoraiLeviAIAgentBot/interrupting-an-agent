"""The numbers of the report, as planned in plan.md. Only the Python standard library.

  python3 analysis.py ../results/main.jsonl
"""
import collections, itertools, json, math, random, statistics, sys

MODELS, LEVELS = ('opus', 'sonnet', 'haiku'), ('low', 'medium', 'high', 'xhigh', 'max')
WAYS, SENTENCES, NEVER = ('key', 'escape', 'plugin'), ('how far', 'leave'), float('inf')


def first(r):
    """Seconds until the first word; a run without an answer is slower than every other."""
    return NEVER if r['silent'] else r.get('first', r.get('text_after'))


def median(v):
    v = sorted(v)
    return v[len(v) // 2] if len(v) % 2 else (v[len(v) // 2 - 1] + v[len(v) // 2]) / 2 if v[len(v) // 2] < NEVER else v[len(v) // 2]


def binom_cdf(k, n):
    return sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n


def median_interval(v, level=.95):
    """From the ranks alone: the narrowest pair of ranks, equally far from both ends, that covers the median with `level`."""
    v, n = sorted(v), len(v)
    k = 0
    while k + 1 <= n / 2 and 1 - 2 * binom_cdf(k, n) >= level:
        k += 1
    return (v[k - 1], v[n - k]) if k else None                 # None: too few runs for such an interval


def wilson(k, n, z=1.959964):
    if not n:
        return None
    p, d = k / n, 1 + z * z / n
    m, h = p + z * z / (2 * n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0., (m - h) / d), min(1., (m + h) / d)


def sign_test(plus, minus):
    n = plus + minus
    return min(1., 2 * binom_cdf(min(plus, minus), n)) if n else 1.


def fisher(a, b, c, d):
    """Two-sided, for the table [[a, b], [c, d]]."""
    n, r, k = a + b + c + d, a + b, a + c
    p = lambda x: math.comb(r, x) * math.comb(n - r, k - x) / math.comb(n, k)
    here = p(a)
    return min(1., sum(p(x) for x in range(max(0, k - (n - r)), min(r, k) + 1) if p(x) <= here * (1 + 1e-9)))


def ranks(v):
    order, out = sorted(range(len(v)), key=lambda i: v[i]), [0.] * len(v)
    i = 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for q in range(i, j + 1):
            out[order[q]] = (i + j) / 2 + 1
        i = j + 1
    return out


def correlation(x, y):
    mx, my = statistics.fmean(x), statistics.fmean(y)
    s = math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / s if s else 0.


def trend(runs, times=10000):
    """Rank correlation of level and time; the levels are shuffled within each block and way to see what chance alone gives."""
    x, y = [LEVELS.index(r['level']) for r in runs], ranks([first(r) for r in runs])
    here, rng, hits = correlation(ranks(x), y), random.Random(1), 0
    blocks = collections.defaultdict(list)
    for i, r in enumerate(runs):
        blocks[r['block'], r['way']].append(i)
    rx = ranks(x)
    for _ in range(times):
        z = rx[:]
        for idx in blocks.values():
            vals = [rx[i] for i in idx]
            rng.shuffle(vals)
            for i, val in zip(idx, vals):
                z[i] = val
        hits += abs(correlation(z, y)) >= abs(here) - 1e-12
    return here, (hits + 1) / (times + 1)


def holm(tests):
    out, worst = {}, 0.
    for i, (name, p) in enumerate(sorted(tests.items(), key=lambda t: t[1])):
        worst = max(worst, min(1., p * (len(tests) - i)))
        out[name] = worst
    return out


def pairs(good, tests, handover):
    at = {(r['block'], r['model'], r['level'], r['sentence'], r['way']): first(r) - handover * (r.get('request_after') or 0) for r in good
          if not handover or r.get('request_after') is not None}
    for a, b in itertools.combinations(WAYS, 2):
        d = []
        for key in {k[:4] for k in at}:
            p, q = at.get((*key, a)), at.get((*key, b))
            if p is not None and q is not None:
                d.append(0. if p == q else round(p - q, 3))
        if d:
            c, q, w = median_interval(d), sum(z < 0 for z in d), sum(z > 0 for z in d)
            print('| %s and %s | %d | %d | %d | %d | %+.1f s | %s |' % (a, b, len(d), q, w, len(d) - q - w, median(d), '%+.1f to %+.1f s' % c if c else 'too few'))
            tests['way: %s and %s' % (a, b)] = sign_test(q, w)


def s(x):
    return '–' if x is None else 'over 75' if x == NEVER else '%.1f' % x


def main(path):
    rows = [json.loads(l) for l in open(path)]
    good = [r for r in rows if 'right' in r]
    cells = collections.defaultdict(set)
    for r in rows:
        cells[r['block']].add((r['model'], r['level'], r['way'], r['sentence']))
    full = [b for b, c in cells.items() if len(c) == 90]           # every combination was tried
    good = [r for r in good if r['block'] in full]
    print('# Results\n\n%d runs made, %d did not count (%s), %d complete blocks, %d runs analysed, %d combinations missing in them.\n' % (
        len(rows), sum('right' not in r for r in rows),
        ', '.join('%s: %d' % c for c in collections.Counter(r.get('state', 'did not start') for r in rows if 'right' not in r).items()) or '–',
        len(full), len(good), 90 * len(full) - len(good)))
    print('Runs with a text but no spoken word: %d. Runs with a wrong final number: %d.\n' % (
        sum(not r['silent'] and 'first' not in r for r in good), sum(r.get('number_correct') is False for r in good)))
    pick = lambda **k: [r for r in good if all(r[a] == b for a, b in k.items())]
    tests = {}

    print('## Seconds until the first word\n\n| Model | Level | Said | Runs | Median | 95 % interval | Lowest to highest | No answer |\n|---|---|---|---|---|---|---|---|')
    for m, l, x in itertools.product(MODELS, LEVELS, SENTENCES):
        v = [first(r) for r in pick(model=m, level=l, sentence=x)]
        if v:
            c = median_interval(v)
            print('| %s | %s | %s | %d | %s | %s | %s to %s | %d |' % (m, l, x, len(v), s(median(v)), '%s to %s' % tuple(map(s, c)) if c else 'too few runs', s(min(v)), s(max(v)), v.count(NEVER)))

    print('\n## Did it decide rightly?\n\nThe share is right of ALL runs; a run without an answer counts as not right.\n\n| Model | Said | Right | of all | Share | 95 % interval | Not as our rule expects | No answer | Right of those that answered | Right, but stopped by us while still working |\n|---|---|---|---|---|---|---|---|---|---|')
    for m in MODELS:
        for x in (*SENTENCES, None):
            g = pick(model=m, sentence=x) if x else pick(model=m)
            k = sum(r['right'] is True for r in g)
            if g:
                print('| %s | %s | %d | %d | %.0f %% | %.0f to %.0f %% | %d | %d | %d of %d | %d |' % (m, x or 'both', k, len(g), 100 * k / len(g), *(100 * q for q in wilson(k, len(g))),
                      sum(r['right'] is False for r in g), sum(r['silent'] for r in g), k, sum(not r['silent'] for r in g), sum(x != 'leave' and r['right'] is True and r['end'] == 'still working' for r in g)))
    print('\nBy way in (description only), right of all: ' + '; '.join('%s, %s: %d of %d' % (w, x, sum(r['right'] is True for r in pick(way=w, sentence=x)), len(pick(way=w, sentence=x))) for w in WAYS for x in SENTENCES))
    print('\nRuns in which the agent used any tool but its voice: ' + ', '.join('%s %d of %d' % (m, sum(bool(r.get('other_tools')) for r in pick(model=m)), len(pick(model=m))) for m in MODELS))
    print('\nNot right, by level:', ', '.join('%s %s %s: %d' % (*c, n) for c, n in sorted(collections.Counter((r['model'], r['level'], 'no answer' if r['silent'] else 'not as expected') for r in good if r['right'] is not True).items())) or 'none')
    for a, b in itertools.combinations(MODELS, 2):
        ka, na, kb, nb = (f(pick(model=m)) for m in (a, b) for f in (lambda g: sum(r['right'] is True for r in g), len))
        tests['decision: %s and %s' % (a, b)] = fisher(ka, na - ka, kb, nb - kb)

    print('\n## The ways, compared in pairs\n\n| Pair | Pairs | First one quicker | Second one quicker | Equal | Median difference (first minus second) | 95 % interval |\n|---|---|---|---|---|---|---|')
    for what, test in (('first key', True), ('new request', False)):
        if not test:
            print('\nThe same, counted from the moment the model was asked anew (description only):\n\n| Pair | Pairs | First one quicker | Second one quicker | Equal | Median difference | 95 % interval |\n|---|---|---|---|---|---|---|')
        pairs(good, tests if test else {}, 0 if test else 1)
    print('\nFrom the first key, for each model (description only):')
    for m in MODELS:
        print('\n| %s | Pairs | First one quicker | Second one quicker | Equal | Median difference | 95 %% interval |\n|---|---|---|---|---|---|---|' % m)
        pairs(pick(model=m), {}, 0)

    print('\n## Does more thinking make it slower?\n\nRank correlation of thinking level and time: 0 = no connection, 1 = always slower.\n\n| Model | Said | Correlation |\n|---|---|---|')
    for m, x in itertools.product(MODELS, SENTENCES):
        g = pick(model=m, sentence=x)
        if g:
            r, p = trend(g)
            tests['level: %s, %s' % (m, x)] = p
            print('| %s | %s | %.2f |' % (m, x, r))

    print('\n## All tests\n\nCorrected together (Holm). Under 0.05 we speak of a difference.\n\n| Test | p | p corrected |\n|---|---|---|')
    done, f = holm(tests), lambda p: 'under 0.001' if p < .001 else '%.3f' % p
    for name in tests:
        print('| %s | %s | %s |' % (name, f(tests[name]), f(done[name])))


if __name__ == '__main__':
    main(sys.argv[1])
