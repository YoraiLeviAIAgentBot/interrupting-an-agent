"""The formula on two real examples: python3 formula_picture.py ../results/main.jsonl ../gallery/formula.svg   (needs numpy)

Fitted to the 150 runs of Opus and Sonnet with "Wait, how far are you?". Seconds until the first word = typical wait x model x level x way in, and one correction for each pair.
"""
import itertools, json, sys
import numpy as np
from analysis import LEVELS, first

F = (('opus', 'sonnet'), LEVELS, ('plugin', 'key', 'escape'))
SHOW = {'opus': 'Opus', 'sonnet': 'Sonnet', 'plugin': 'Plugin: hard', 'key': 'Steering: send now', 'escape': 'Escape, then send'}


def row(o, pairs):
    b = [np.array([float(o[i] == v) for v in f]) for i, f in enumerate(F)]
    b = [c[:-1] - c[-1] for c in b]
    return np.concatenate([np.ones(1)] + b + ([np.outer(b[i], b[j]).ravel() for i, j in itertools.combinations(range(3), 2)] if pairs else []))


def main(runs, out):
    data = [r for r in map(json.loads, open(runs)) if r['model'] != 'haiku' and r['sentence'] == 'how far' and 'silent' in r and first(r)]
    keys, y = [(r['model'], r['level'], r['way']) for r in data], np.log([first(r) for r in data])
    fit = {p: np.linalg.lstsq(np.array([row(k, p) for k in keys]), y, rcond=None)[0] for p in (False, True)}
    b, n, factor = fit[False], 1, {}
    for f in F:
        c = b[n:n + len(f) - 1]
        n += len(f) - 1
        factor.update({v: float(np.exp(q)) for v, q in zip(f, list(c) + [-c.sum()])})
    t = lambda x, y, s, size=17, more='': '<text x="%.1f" y="%.1f" font-size="%d" %s>%s</text>' % (x, y, size, more, s)
    B, MID, SOFT = 'font-weight="700"', 'text-anchor="middle"', 'fill="#45454d"'
    o = [t(20, 40, 'The formula: a typical wait, multiplied by one factor for each thing we change', 27, B),
         t(20, 72, 'Two real examples, calculated from %d runs of the first tests (Opus and Sonnet, “Wait, how far are you?”). A factor of 1 changes nothing.' % len(data))]
    print(len(data), 'typical', float(np.exp(b[0])), factor)
    for y0, k, title in ((110, ('opus', 'xhigh', 'escape'), 'Here multiplying is enough'), (370, ('sonnet', 'max', 'plugin'), 'Here two things act together, and it needs a correction')):
        plain, full = (float(np.exp(row(k, p) @ fit[p])) for p in (False, True))
        real = sorted(first(r) for r, q in zip(data, keys) if q == k)
        o.append(t(20, y0 + 22, title, 21, B))
        cells = [('typical wait', '%.2f s' % np.exp(b[0]), '#f0f0f4')] + [(SHOW.get(v, v), '× %.2f' % factor[v], '#e4edfb') for v in k]
        if abs(full / plain - 1) > .1:
            cells.append(('pairs', '× %.2f' % (full / plain), '#fdebd8'))
            result = full
        else:
            result = plain
        for i, (a, v, c) in enumerate(cells + [('formula says', '= %.1f s' % result, '#e6f3e9')]):
            x = 20 + i * 190
            o += ['<rect x="%d" y="%d" width="178" height="84" rx="10" fill="%s"/>' % (x, y0 + 40, c), t(x + 89, y0 + 66, a, 16, MID + ' ' + SOFT), t(x + 89, y0 + 104, v, 26, MID + ' ' + B)]
        X = lambda s: 250 + s * 100
        yy = y0 + 178
        o += ['<path d="M%d %dH%d" stroke="#c8c8d0" stroke-width="2"/>' % (X(0), yy, X(10)), t(20, yy + 6, 'What really came out:', 17, B)]
        o += [t(X(s), yy + 26, '%d s' % s, 14, MID + ' ' + SOFT) for s in range(0, 11, 2)]
        o += ['<circle cx="%.1f" cy="%d" r="8" fill="#1f5fbf" stroke="#fff" stroke-width="2"/>' % (X(v), yy) for v in real]
        o.append('<path d="M%.1f %dv34" stroke="#1d7a3e" stroke-width="5"/>' % (X(result), yy - 17))
        print(k, plain, full, [round(v, 1) for v in real])
    o += [t(20, 604, 'Blue dots: the five real runs. Green line: what the formula says. A single run usually lies about 10 % away from it.', 16, SOFT)]
    r = y - np.array([row(k, True) for k in keys]) @ fit[True]
    print('typical miss', float(np.exp(np.median(abs(r)))))
    open(out, 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 626" font-family="system-ui, sans-serif" fill="#16161a"><rect width="100%%" height="100%%" fill="#fff"/>%s</svg>' % '\n'.join(o))


if __name__ == '__main__':
    main(*sys.argv[1:3])
