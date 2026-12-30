"""Compares the trial with the old runs. Written BEFORE the trial.

python3 compare_trial.py ../results ../gallery/trial-empty.svg                        the old runs, and empty places for the trial
python3 compare_trial.py ../results ../gallery/trial.svg ../results/small.jsonl       with the trial: the answer is in the picture
python3 compare_trial.py ../results ../gallery/trial-try-1.svg invented 1              invented numbers, to test this program (1, 1.8, 3 times the old spread; or "odd")

Trial: 24 runs, Opus at medium, Plugin: hard, cut in after four seconds; 4 tasks x 3 wordings x 2.
Spread = standard deviation of the logarithm of "seconds from the cut to the result". 0.14 means: a typical run lies about 15 % off.
The rules, fixed beforehand:
1. A task with fewer than 5 of 6 right results goes out. So does a task whose own spread is above 0.28. If more than one task goes out: no answer, find other tasks.
2. The tasks may differ in length; every later run knows its task and wording. What counts is the spread that is LEFT within a task and a wording:
   up to 0.14 -> 360 combinations. Up to 0.19 -> 480. Above -> neither is enough, find out why first.
   (The old runs had 0.094; 0.14 and 0.19 are one and a half times and twice that.)
"""
import json, math, random, sys
from statistics import mean, stdev, variance

NAMES = {'multiply': 'multiplication', 'walk': 'walk on a grid', 'seats': 'seating puzzle', 'route': 'shortest route'}
WORDINGS, LIMITS, WILD, NEEDED = 3, (.14, .19), .28, 5
BLUE, ORANGE, GREEN, RED = '#1f5fbf', '#b85c00', '#1d7a3e', '#c2410c'


def old_runs(d):
    """Opus, low to xhigh, all three hard ways, "how far": always the same task and wording. Spread within each group of five."""
    groups = {}
    for r in map(json.loads, open(d + '/main.jsonl')):
        if (r.get('model'), r.get('sentence')) == ('opus', 'how far') and r['level'] != 'max' and r.get('right') and r.get('number_after'):
            groups.setdefault((r['level'], r['way']), []).append(r['number_after'])
    squares = sum((len(v) - 1) * variance(map(math.log, v)) for v in groups.values())
    return math.sqrt(squares / sum(len(v) - 1 for v in groups.values())), sum(map(len, groups.values())), sorted(groups['medium', 'plugin'])


def invented(noise):
    rng, odd = random.Random(5), noise == 'odd'
    k = 1 if odd else float(noise)
    return [{'kind': 'trial', 'state': 'counts', 'task': n, 'wording': w, 'right': not (odd and n == 'seats' and w), 'number_after': m * math.exp((0, .02, -.03)[w] + rng.gauss(0, .094 * k))}
            for n, m in zip(NAMES, (13.5, 19, 24, 11)) for w in range(WORDINGS) for _ in range(2)]


def left_over(good):
    """Spread after taking out tasks and wordings: least squares by turns, so that a missing run does no harm."""
    a, b, y = {}, {}, [math.log(r['number_after']) for r in good]
    for _ in range(200):
        for e, key, other, okey in ((a, 'task', b, 'wording'), (b, 'wording', a, 'task')):
            for k in {r[key] for r in good}:
                e[k] = mean(q - other.get(r[okey], 0) for q, r in zip(y, good) if r[key] == k)
    rest = [q - a[r['task']] - b[r['wording']] for q, r in zip(y, good)]
    return math.sqrt(sum(q * q for q in rest) / (len(good) - len(a) - len(b) + 1)), a, b


def main(d, out, trial=None, noise='1'):
    old, count, dots = old_runs(d)
    made_up = trial == 'invented'
    runs = invented(noise) if made_up else [json.loads(l) for l in open(trial)] if trial else []
    runs = [r for r in runs if r.get('kind') == 'trial' and r['state'] in ('counts', 'finished before')]
    good = [r for r in runs if r.get('right') and r.get('number_after')]
    of = {n: [r for r in good if r['task'] == n] for n in NAMES}
    gone = [n for n in NAMES if runs and (len(of[n]) < NEEDED or stdev(math.log(r['number_after']) for r in of[n]) > WILD)]
    t = lambda x, y, s, size=17, more='': '<text x="%.1f" y="%.1f" font-size="%d" %s>%s</text>' % (x, y, size, more, s)
    B, MID, END, SOFT = 'font-weight="700"', 'text-anchor="middle"', 'text-anchor="end"', 'fill="#45454d"'
    top = max([30] + [r['number_after'] * 1.05 for r in good])
    step = next(s for s in (5, 10, 20, 50, 100) if top / s <= 8)
    X = lambda s: 330 + s * 900 / top
    ticks = range(0, int(top) + 1, step)
    o = [t(20, 40, 'Do the times lie further apart with other tasks and other words?', 27, B), t(20, 72, 'Seconds from the cut to the result. Opus at medium, Plugin: hard, cut in after four seconds. One dot is one run.')]
    if made_up:
        o += ['<rect x="1090" y="14" width="290" height="40" rx="8" fill="%s"/>' % RED, t(1235, 41, 'INVENTED NUMBERS', 21, MID + ' fill="#fff" ' + B)]
    o += ['<path d="M%.1f 96V430" stroke="#e2e2e8"/>' % X(s) for s in ticks] + [t(X(s), 450, '%d s' % s, 14, MID + ' ' + SOFT) for s in ticks]
    o += [t(20, 122, 'Old runs', 20, B), t(20, 146, 'multiplication, same words', 15, SOFT)]
    o += ['<circle cx="%.1f" cy="%d" r="8" fill="#6b6b76" stroke="#fff" stroke-width="2"/>' % (X(v), 114 + 9 * (i % 3)) for i, v in enumerate(dots)]
    o += [t(20, 196, 'Trial', 20, B), t(76, 196, '3 wordings, twice each', 15, SOFT)]
    for i, (n, label) in enumerate(NAMES.items()):
        y = 236 + i * 52
        o += [t(316, y + 5, label, 17, END + ' ' + B), '<path d="M%d %dH1230" stroke="#d4d4dc"/>' % (X(0), y)]
        for j, c in enumerate((BLUE, ORANGE, GREEN)):
            for r in of[n]:
                if r['wording'] == j:
                    o.append('<circle cx="%.1f" cy="%d" r="8" fill="%s" stroke="%s" stroke-width="2"/>' % (X(r['number_after']), y + 11 * (j - 1), '#fff' if n in gone else c, c if n in gone else '#fff'))
            if not runs:
                o += ['<circle cx="%d" cy="%d" r="8" fill="none" stroke="%s" stroke-width="2" stroke-dasharray="3 3"/>' % (1268 + j * 40, y - 10 + 20 * k, c) for k in (0, 1)]
        if runs:
            o.append(t(1385, y + 5, '%d of %d right' % (len(of[n]), sum(r['task'] == n for r in runs)), 15, END + ' ' + SOFT))
    if not runs:
        o.append(t(1380, 450, 'empty: not run yet', 15, END + ' ' + SOFT))
    for j, c in enumerate((BLUE, ORANGE, GREEN)):
        o += ['<circle cx="%d" cy="190" r="7" fill="%s"/>' % (338 + j * 130, c), t(352 + j * 130, 196, 'wording %d' % (j + 1), 15)]
    G = lambda v: 330 + min(v, .3) * 3000
    o += [t(20, 504, 'How far is a typical run', 20, B), t(20, 528, 'off its own middle?', 20, B)]
    for a, b, c, s in ((0, .14, GREEN, '360 are enough'), (.14, .19, ORANGE, 'take 480'), (.19, .3, RED, 'neither is enough')):
        o += ['<rect x="%.1f" y="490" width="%.1f" height="44" fill="%s" opacity=".2"/>' % (G(a), G(b) - G(a), c), t((G(a) + G(b)) / 2, 518, s, 18, MID + ' ' + B + ' fill="%s"' % c)]
    o += [t(G(v), 556, s, 15, MID + ' ' + SOFT) for v, s in ((0, '0 %'), (.14, '15 %'), (.19, '21 %'), (.3, '35 %'))]
    o += ['<path d="M%.1f 484v56" stroke="#6b6b76" stroke-width="4" stroke-dasharray="5 4"/>' % G(old), t(G(old), 576, 'old runs: %.0f %%' % (100 * math.exp(old) - 100), 15, MID + ' ' + B)]
    print('old spread %.3f from %d runs; out: %s' % (old, count, gone))
    if not runs:
        o += [t(20, 624, 'Answer: not yet. A black mark will stand here as soon as the 24 runs are done.', 23, B),
              t(20, 656, 'Fixed now: the two borders; a task with fewer than 5 of 6 right results, or with wild times, goes out; if more than one goes out, there is no answer.', 17)]
    elif len(gone) > 1:
        o.append(t(20, 624, 'No answer: %s go out. Find other tasks first.' % ' and '.join(NAMES[n] for n in gone), 23, B + ' fill="%s"' % RED))
        print('no answer')
    else:
        keep = [r for r in good if r['task'] not in gone]
        left, a, b = left_over(keep)
        words, color = ('360 combinations are enough', GREEN) if left <= LIMITS[0] else ('take 480 combinations', ORANGE) if left <= LIMITS[1] else ('neither is enough, find out why first', RED)
        o += ['<path d="M%.1f 480v64" stroke="#16161a" stroke-width="7"/>' % G(left), t(20, 624, 'Answer: a typical run is %.0f %% off. So: %s.' % (100 * math.exp(left) - 100, words), 23, B + ' fill="%s"' % color),
              t(20, 656, ('Out (open dots): %s. ' % NAMES[gone[0]] if gone else 'All four tasks stay. ') + 'Between the slowest and the quickest wording: %.0f %%.' % (100 * math.exp(max(b.values()) - min(b.values())) - 100), 17)]
        print('left over %.3f -> %s' % (left, words))
    open(out, 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 680" font-family="system-ui, sans-serif" fill="#16161a"><rect width="100%%" height="100%%" fill="#fff"/>%s</svg>' % '\n'.join(o))


if __name__ == '__main__':
    main(*sys.argv[1:])
