"""Question A for the main round: is the thread lost or kept? Written BEFORE the runs.   (needs numpy)

python3 compare_main.py ../results/main-round.jsonl ../gallery/kept-or-lost.svg ../results/undisturbed.jsonl
python3 compare_main.py invented ../gallery/main-try.svg ../plan-design.json     invented numbers: Opus lost, Sonnet kept, Haiku half of the runs each

One line per run: {"model", "level", "hard": true/false, "text": 0/1, "question": 0/1, "moment": share of the sum done when the thought stopped, "rest": time from the cut to the final number / usual whole sum}.
For each model on its own, hard ways only: rest = start of its level + slope x moment + text + question. The slope decides, with its 95 % interval; the borders are fixed: the whole interval above -0.4 = mostly lost, below -0.6 = mostly kept, everything else = we can't tell.
"Mostly kept" needs one thing more: if some runs keep the thread and others lose it, the line alone says "kept" too often. So of the runs cut in at 3/4 at most one in five
may have needed more than 0.7 of the usual time from the first word to the number.
"""
import json, random, sys
import numpy as np

MODELS, LEVELS = ('opus', 'sonnet', 'haiku'), ('low', 'medium', 'high', 'xhigh', 'max')
NAME = {'opus': 'Opus 5.6', 'sonnet': 'Sonnet 5.6', 'haiku': 'Haiku 5.5'}
T95 = {30: 2.04, 40: 2.02, 50: 2.01, 60: 2.0, 80: 1.99}


def invented(design):
    rng, out = random.Random(3), []
    spread = {'opus': .14, 'sonnet': .17, 'haiku': .27}
    for m, l, w, k, t, q in json.load(open(design)):
        model, hard, moment = MODELS[m], w < 3, (.125, .25, .5, .75)[k]
        kept = not hard or model == 'sonnet' or (model == 'haiku' and rng.random() < .5)
        out.append({'model': model, 'level': LEVELS[l], 'hard': hard, 'text': t, 'question': q, 'moment': moment, 'rest': (1 - moment if kept else 1) * (1 + rng.gauss(0, spread[model])) + .1 + .03 * q})
    return out


def slope(runs):
    """rest = own height of the cell (model, level, task) + slope x moment + way + text + question.

    The usual time of a cell comes from two runs only, so each cell gets its own height; it is held near the common one (its chance is half of that of one run:
    two runs). A longer rest scatters more, so runs are weighted by the size that the line expects. Interval: from the weighted fit, 1.96 to 2 standard errors.
    """
    cells = sorted({(r['level'], r.get('task', '')) for r in runs})
    ways = sorted({r.get('way', '') for r in runs})[1:]
    X = np.array([[r['moment'], 1, r['text'] - .5, r['question'] - .5] + [float(r.get('way') == w) for w in ways] + [float((r['level'], r.get('task', '')) == c) for c in cells] for r in runs])
    y = np.array([r['rest'] for r in runs])
    fixed = X.shape[1] - len(cells)
    hold = np.diag([0.] * fixed + [2.] * len(cells))
    size = np.ones(len(y))
    for _ in range(30):
        W = 1 / size ** 2
        H = np.linalg.inv(X.T @ (X * W[:, None]) + hold)
        b = H @ (X.T @ (W * y))
        size = np.maximum(X @ b, .15 * np.median(y))
    free = len(y) - np.trace(H @ (X.T @ (X * W[:, None])))
    error = np.sqrt((W * (y - X @ b) ** 2).sum() / free * H[0, 0])
    wide = T95[min(T95, key=lambda k: abs(k - free))] * error
    return b[0], b[0] - wide, b[0] + wide


def verdict(low, high):
    if low > -.4: return 'MOSTLY LOST', '#c2410c'
    if high < -.6: return 'MOSTLY KEPT', '#1d7a3e'
    return 'WE CAN’T TELL', '#45454d'


def real(source, undisturbed):
    """The runs as series.py wrote them, in the shape that the comparison needs. Only runs with the right number."""
    from plan_main import usual
    time, out = usual(undisturbed), []
    for r in map(json.loads, open(source)):
        if r['kind'] == 'main' and r.get('used', True) and r['state'] == 'counts' and r.get('right') and r.get('number_after'):
            u = time[r['model'], r['level'], r['task']]
            out.append(dict(model=r['model'], level=r['level'], task=r['task'], way=r['way'], hard=r['way'] in ('plugin', 'key', 'escape'), text=r['text'], question=int(r['question'] == 'other'),
                            share=r['share'], moment=r['interrupted_after'] / u, rest=r['number_after'] / u, talk=(r.get('first') or 0) / u))
    return out


def main(source, out, design=None):
    made_up = source == 'invented'
    runs = invented(design) if made_up else real(source, design) if design else [json.loads(l) for l in open(source)]
    t = lambda x, y, s, size=17, more='': '<text x="%.1f" y="%.1f" font-size="%d" %s>%s</text>' % (x, y, size, more, s)
    B, MID, END, SOFT = 'font-weight="700"', 'text-anchor="middle"', 'text-anchor="end"', 'fill="#45454d"'
    o = [t(20, 40, 'Is the thread lost or kept?', 27, B), t(20, 72, 'One dot is one run that we stopped. The higher the dot, the longer it still took after the cut. 1 = as long as a whole task.')]
    if made_up:
        o += ['<rect x="1090" y="14" width="290" height="40" rx="8" fill="#c2410c"/>', t(1235, 41, 'INVENTED NUMBERS', 21, MID + ' fill="#fff" ' + B)]
    soft = slope([r for r in runs if not r['hard']])
    control = soft[2] < -.6
    print('control, soft ways: %.2f (%.2f to %.2f) %s' % (*soft, 'fine' if control else 'WRONG: conclude nothing'))
    for i, m in enumerate(MODELS):
        g = [r for r in runs if r['hard'] and r['model'] == m]
        b, low, high = slope(g)
        word, color = verdict(low, high)
        last = [r['rest'] - r['talk'] > .7 for r in g if r.get('share', r['moment']) > .7 and 'talk' in r]
        if last:
            print(m, 'cut in at 3/4: %d of %d needed more than 0.7 of the usual time after the first word' % (sum(last), len(last)))
            if word == 'MOSTLY KEPT' and sum(last) > len(last) / 5:
                word, color = verdict(-1, 1)
        cut = slope([r for r in g if r['moment'] < .7])
        print(m, len(g), 'slope %.2f (%.2f to %.2f) %s' % (b, low, high, word), '| without the last moment %.2f (%.2f to %.2f)' % cut)
        left, X, Y = 70 + i * 455, lambda s, i=i: 70 + i * 455 + 20 + s * 400, lambda v: 460 - min(v, 2) * 160
        o += [t(left, 122, NAME[m], 21, B)]
        for v in (0, .5, 1, 1.5, 2):
            o += ['<path d="M%d %.1fH%d" stroke="#e2e2e8"/>' % (left, Y(v), left + 360), t(left - 8, Y(v) + 5, '%g' % v, 14, END + ' ' + SOFT)]
        o += [t(X(s), 484, n, 15, MID) for s, n in ((.125, '1/8'), (.25, '1/4'), (.5, '1/2'), (.75, '3/4'))]
        mx, my = np.mean([r['moment'] for r in g]), np.mean([r['rest'] for r in g])
        o += ['<path d="M%.1f %.1fL%.1f %.1f" stroke="%s" stroke-width="5"/>' % (X(.08), Y(my + b * (.08 - mx)), X(.8), Y(my + b * (.8 - mx)), color)]
        o += ['<circle cx="%.1f" cy="%.1f" r="5" fill="#16161a" opacity=".45"/>' % (X(r['moment']) + (j % 7 - 3) * 5, Y(r['rest'])) for j, r in enumerate(g)]
        o += [t(left + 180, 508, 'moment we cut in, share of the task', 15, MID + ' ' + SOFT), t(left, 552, word, 27, B + ' fill="%s"' % color), t(left, 580, 'slope %.2f, range %.2f to %.2f' % (b, low, high), 16)] + ([t(left, 602, 'This hangs on how one run is counted.', 16, B)] if m == 'opus' and not made_up else [])
    high_up = sum(r['rest'] > 2 for r in runs if r['hard'])
    if high_up:
        o.append(t(1380, 72, '1 dot lies above 2 and is drawn at 2.' if high_up == 1 else '%d dots lie above 2 and are drawn at 2.' % high_up, 15, END + ' ' + SOFT))
    o += [t(20, 624, 'Flat line (0): lost. Falling line (−1): kept. Fixed before the runs: the whole range above −0.4 is mostly lost, below −0.6 is mostly kept, everything else: we can’t tell.', 16, SOFT),
          t(20, 650, 'A check of our measuring: if we let the agent finish, the line must fall. It does: slope %.2f.' % soft[0] if control else 'Control: the soft ways must fall. They don’t, so we conclude nothing.', 16, SOFT)]
    open(out, 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 672" font-family="system-ui, sans-serif" fill="#16161a"><rect width="100%%" height="100%%" fill="#fff"/>%s</svg>' % '\n'.join(o))


if __name__ == '__main__':
    main(*sys.argv[1:])
