"""The pictures for the three wishes of question 5.   (needs numpy)     python3 wishes.py KIT RESULTS GALLERY

work-fits.svg, both-fits.svg       simple: the highest thinking level that still fits into your seconds, cut in at half. Same formula and same rule (four of five runs in time) as budget_six.py.
reply-all.svg, work-all.svg, both-all.svg       every run of the big round as a dot, measured, no formula.
The wishes were looked at after the data; they were not planned. Runs without a reply or a right result count as "never", they are not left out.
"""
import json, math, sys
sys.path.insert(0, sys.argv[1])
from bars import fits, load, HARD, LEVELS, MODELS, TASKS, WAYS
RES, OUT = sys.argv[2] + '/', sys.argv[3] + '/'
LINE = {'low': '#1c8a4b', 'medium': '#1479b8', 'high': '#7a3fc4', 'xhigh': '#c96a00', 'max': '#c01f36'}
PALE = {None: '#f0f0f3', 'low': '#cdeeda', 'medium': '#cbe6f8', 'high': '#e4d6f7', 'xhigh': '#ffe2bd', 'max': '#fbd0d5'}
RED, SOFT, NEVER = '#c2410c', '#45454d', float('inf')
SHARE = {.125: (3.2, -13), .25: (4.4, -5), .5: (5.6, 4), .75: (6.8, 14)}      # size of the dot, and its height in the row
BLOCKS = (('Stop it', HARD), ('Let it finish', WAYS[3:]))


def tx(x, y, s, z=16, w=400, f='#16161a', a='start'):
    return '<text x="%.1f" y="%.1f" style="font:%d %dpx system-ui,sans-serif;fill:%s;text-anchor:%s">%s</text>' % (x, y, w, z, f, a, s)


def save(name, w, h, label, body):
    open(OUT + name, 'w', encoding='utf-8').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" role="img" aria-label="%s"><rect width="%d" height="%d" fill="#fff"/>%s</svg>' % (w, h, label, w, h, '\n'.join(body)))


def colours(need, X, y, h, last):
    """The bar: from each edge on the highest level that fits."""
    o, edges = ['<rect x="%.1f" y="%d" width="%.1f" height="%d" fill="%s"/>' % (X(1), y, X(last) - X(1), h, PALE[None])], sorted(v for v in need.values() if v < last)
    for a, b in zip(edges, edges[1:] + [last]):
        best = [l for l in LEVELS if need[l] <= a][-1]
        o.append('<rect x="%.1f" y="%d" width="%.1f" height="%d" fill="%s"/>' % (X(a), y, X(b) - X(a), h, PALE[best]))
        if need[best] == a:
            o.append('<path d="M%.1f %dv%d" stroke="%s" stroke-width="3"/>' % (X(a), y, h, LINE[best]))
    return o


runs, time = load(RES + 'main-round.jsonl', RES + 'undisturbed.jsonl')
bars = json.load(open(RES + 'bars.json'))


def in_time():
    """For one new run, cut in at half: after how many seconds has the wish come true in four of five?"""
    need = {}
    for m in MODELS:
        f = fits(runs, m)
        for name, ways in BLOCKS:
            kind = 'hard' if ways == HARD else 'soft'
            for l in LEVELS:
                cases = [dict(level=l, way=w, task=t, moment=.5, text=x, question=q) for w in ways for t in TASKS for x in (0, 1) for q in ('work', 'other')]
                v = f['later_' + kind].at(cases, single=True)
                b = bars['%s %s %s' % (m, l, kind)]
                work = (v[0] + .84 * (v[2] - v[0]) / 2 - .5) * b['usual']
                if b['finished'] < .8 * b['runs']:
                    work = NEVER                              # fewer than four of five runs brought a right result
                need[m, name, l] = dict(work=work, both=max(work, b['in_time']))
    return need


def simple(name, kind, title, sub, need):
    X = lambda v: 14 + 532 * math.log(v / 2) / math.log(100)
    X1 = lambda v: X(max(v, 2))
    o, x = [tx(14, 28, title, 21, 700), tx(14, 53, sub, 15, 400, SOFT)], 14
    for l in LEVELS:
        o += ['<rect x="%d" y="68" width="24" height="16" rx="3" fill="%s"/><path d="M%d 68v16" stroke="%s" stroke-width="3"/>' % (x, PALE[l], x + 2, LINE[l]), tx(x + 30, 82, l, 15, 700, LINE[l])]
        x += {'low': 74, 'medium': 104, 'high': 82, 'xhigh': 90, 'max': 80}[l]
    o.append(tx(14, 108, 'Dark line: from here on, four of five runs are in time.', 14, 400, SOFT))
    ticks, y = (2, 5, 10, 20, 50, 100, 200), 134
    o += [tx(X(v), y, '%d s' % v, 14, 700, '#16161a', 'start' if v == 2 else 'end' if v == 200 else 'middle') for v in ticks]
    y += 12
    for m in MODELS:
        o.append(tx(14, y + 20, m.capitalize(), 19, 700))
        if m == 'haiku':
            o.append(tx(80, y + 20, 'not drawn: too many runs never got there.', 15, 600, RED))
            y += 42
            continue
        y += 26
        for block, _ in BLOCKS:
            n = {l: need[m, block, l][kind] for l in LEVELS}
            o += [tx(14, y + 15, block, 15, 600, SOFT)] + colours(n, X1, y + 21, 28, 200)
            never = [l for l in LEVELS if n[l] == NEVER]
            if never:
                o.append(tx(104, y + 15, 'never fits: %s (too few right results)' % ', '.join(never), 14, 600, RED))
            late = [l for l in LEVELS if 200 <= n[l] < NEVER]
            if late:
                o.append(tx(546, y + 15, '%s: later than 200 s' % ', '.join(late), 14, 600, RED, 'end'))
            y += 56
        y += 10
    o += ['<path d="M%.1f 140V%d" stroke="#16161a" stroke-opacity=".16"/>' % (X(v), y - 12) for v in ticks]
    can = lambda b: [l for l in LEVELS if need['opus', b, l][kind] <= 20]
    o += [tx(14, y + 12, 'Example: you can wait 20 seconds, with Opus.', 15, 700), tx(14, y + 34, 'Stop it: %s. Let it finish: %s.' % tuple('up to ' + can(b)[-1] if can(b) else 'no level fits' for b, _ in BLOCKS), 15, 700),
          tx(14, y + 58, 'Cut in at half of the task. Calculated by the formula, not counted;', 14, 400, SOFT), tx(14, y + 78, 'this part of it was not tested on new runs.', 14, 400, SOFT)]
    save(name, 560, y + 94, title, o)
    print(name, {k: round(v[kind], 1) for k, v in need.items()})


def advanced(name, value, title, sub, nothing):
    W, L, R, LAST = 1500, 170, 1130, 120
    X = lambda v: L + (R - L) * math.log(max(v, 1)) / math.log(LAST)
    ticks, o, x = (1, 2, 3, 5, 10, 20, 30, 60, 120), [tx(20, 40, title, 28, 700), tx(20, 72, sub, 17)], 20
    for l in LEVELS:
        o += ['<circle cx="%d" cy="102" r="7" fill="%s"/>' % (x + 8, LINE[l]), tx(x + 22, 108, l, 17, 700, LINE[l])]
        x += 105
    o.append(tx(x + 6, 108, 'Every dot is one run. Its size and height: how much of the task was done at the cut', 16))
    x += 700
    for s, n in ((.125, '1/8'), (.25, '1/4'), (.5, '1/2'), (.75, '3/4')):
        o += ['<circle cx="%d" cy="%.1f" r="%.1f" fill="#55555e"/>' % (x, 102 + SHARE[s][1] * .5, SHARE[s][0]), tx(x + 12, 108, n, 16)]
        x += 62
    o += ['<path d="M28 126l8 8l-8 8l-8 -8z" fill="#fff" stroke="#16161a" stroke-width="2"/>', tx(44, 140, 'the middle run', 16), '<circle cx="190" cy="134" r="9" fill="none" stroke="#16161a" stroke-width="3"/>', tx(208, 140, '4 of 5 are in time', 16),
          '<path d="M380 127v14M380 134h50M430 127v14" stroke="#55555e" stroke-width="2"/>', tx(440, 140, 'from the quickest to the slowest run', 16),
          tx(740, 140, '+2', 16, 700), tx(768, 140, 'runs later than %d seconds' % LAST, 16), tx(1010, 140, 'Bar: the highest level that fits, by the rings below it', 16)]
    y, seen, total = 176, 0, 0
    for m in MODELS:
        o += ['<path d="M20 %dH%d" stroke="#16161a" stroke-width="3"/>' % (y, W - 20), tx(20, y + 34, {'opus': 'Opus 5.6', 'sonnet': 'Sonnet 5.6', 'haiku': 'Haiku 5.5'}[m], 24, 700)]
        if m == 'haiku':
            o.append(tx(165, y + 33, 'Only rough: its times jump about.', 16, 700, RED))
        y += 66
        for block, ways in BLOCKS:
            rows, need = {}, {}
            for l in LEVELS:
                g = [(value(r), r) for r in runs if (r['model'], r['level']) == (m, l) and r['way'] in ways]
                g.sort(key=lambda p: p[0])
                rows[l] = g
                need[l] = g[math.ceil(.8 * len(g)) - 1][0]
                total += len(g)
            top = y
            o += [tx(20, y + 21, block, 19, 700)] + [tx(X(v), y - 4, '%d s' % v, 14, 700, SOFT, 'middle') for v in ticks]
            bar = colours({l: min(v, LAST) for l, v in need.items()}, X, y + 4, 24, LAST)
            o += [tx(R + 120, y + 20, 'middle', 14, 700, SOFT, 'end'), tx(R + 200, y + 20, '4 of 5', 14, 700, SOFT, 'end'), tx(R + 216, y + 20, nothing, 14, 700, SOFT)]
            y += 34
            body = []
            for l in LEVELS:
                g, mid = rows[l], y + 24
                got = [v for v, _ in g if v < NEVER]
                far, none = sum(LAST < v for v in got), len(g) - len(got)
                body += ['<rect x="%d" y="%d" width="%d" height="46" fill="#f8f8fa"/>' % (L, y + 1, R - L), tx(L - 14, mid + 6, l, 17, 700, LINE[l], 'end')]
                a, b = X(got[0]), X(min(got[-1], LAST))
                body.append('<path d="M%.1f %dv18M%.1f %dH%.1f%s" stroke="%s" stroke-width="2" fill="none"/>' % (a, mid - 9, a, mid, b, 'l-8 -6m8 6l-8 6' if far else 'M%.1f %dv18' % (b, mid - 9), LINE[l]))
                left = '%.1f' % got[0]
                body += [tx(a - 9, mid + 5, left, 13, 400, LINE[l], 'end' if a - 9 > L + 24 else 'start') if a - 9 > L + 24 else tx(L + 3, mid - 12, left, 13, 400, LINE[l])]
                body += [tx(b + 10, mid + 5, '%.1f' % got[-1], 13, 400, LINE[l])] if not far else [tx(R + 8, mid + 5, '+%d' % far, 15, 700, LINE[l])]
                for v, r in g:
                    if v <= LAST:
                        rad, dy = SHARE[r['share']]
                        body.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" fill-opacity=".72" stroke="#fff" stroke-width="1"><title>%s: %.1f s</title></circle>' % (X(v), mid + dy, rad, LINE[l], r['file'], v))
                        seen += 1
                middle = [v for v, _ in g][(len(g) - 1) // 2] if len(g) % 2 else (g[len(g) // 2 - 1][0] + g[len(g) // 2][0]) / 2
                if middle <= LAST:
                    body.append('<path d="M%.1f %dl8 8l-8 8l-8 -8z" fill="#fff" fill-opacity=".85" stroke="#16161a" stroke-width="2"/>' % (X(middle), mid - 8))
                if need[l] <= LAST:
                    body.append('<circle cx="%.1f" cy="%d" r="10" fill="none" stroke="#16161a" stroke-width="3"/>' % (X(need[l]), mid))
                show = lambda v: 'never' if v == NEVER else '%.1f s' % v
                body += [tx(R + 120, mid + 6, show(middle), 16, 400, '#16161a', 'end'), tx(R + 200, mid + 6, show(need[l]), 16, 700, RED if need[l] == NEVER else '#16161a', 'end'), tx(R + 216, mid + 6, '%d of %d' % (none, len(g)), 16, 700 if none else 400, RED if none else SOFT)]
                y += 48
            o += bar + ['<path d="M%.1f %dV%d" stroke="#16161a" stroke-opacity=".14"/>' % (X(v), top + 2, y) for v in ticks] + body
            y += 34
        y += 4
    o += [tx(20, y + 4, 'Measured, not calculated. All moments of the cut together, so the edges differ from the simple picture, which holds for a cut at half. Each step to the right is a multiple.', 15, 400, SOFT),
          tx(20, y + 27, 'A run without %s counts as “never”, so it can push the ring to the right or away. Middle run: the same rule.' % {'no reply': 'a spoken reply', 'no result': 'a right result', 'not both': 'both'}[nothing], 15, 400, SOFT),
          tx(20, y + 50, '%d runs. Not in it: 14 more, in which the agent had finished before it was interrupted. Looked at after we had the data; not planned.' % total, 15, 400, SOFT)]
    save(name, W, y + 70, title, o)
    print(name, 'runs', total, 'dots', seen)


reply = lambda r: r.get('first') or NEVER
work = lambda r: r['number_after'] if r.get('number_after') and r.get('right') else NEVER
need = in_time()
simple('work-fits.svg', 'work', 'When is the old work complete?', 'Find your seconds, go down: the highest level that still fits.', need)
simple('both-fits.svg', 'both', 'When is everything done?', 'Find your seconds, go down: the highest level that still fits.', need)
advanced('reply-all.svg', reply, 'Only a reply: every run', 'Seconds from the cut until the first word of a reply. The words reached the agent in one of six ways.', 'no reply')
advanced('work-all.svg', work, 'Only the old work: every run', 'Seconds from the cut until the old work is complete, with the right result.', 'no result')
advanced('both-all.svg', lambda r: max(reply(r), work(r)), 'Everything done: every run', 'Seconds from the cut until both are there, the first word of a reply and the right result of the old work. The later of the two counts.', 'not both')
for l in ('xhigh', 'max'):
    v = sorted(r['number_after'] for r in runs if (r['model'], r['level']) == ('sonnet', l) and r['way'] in HARD and r.get('number_after'))
    print('sonnet', l, 'stopped, seconds from the cut to the result, measured', [round(q, 1) for q in v])
