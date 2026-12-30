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
                need[m, name, l] = dict(work=work, both=max(work, b['in_time']), reply=b['in_time'])
    return need


def simple(name, kind, title, sub, need):
    X = lambda v: 14 + 532 * math.log(v / 2) / math.log(100)
    X1 = lambda v: X(max(v, 2))
    o, x = [tx(14, 28, title, 19, 700), tx(14, 53, sub, 15, 400, SOFT)], 14
    for l in LEVELS:
        o += ['<rect x="%d" y="68" width="24" height="16" rx="3" fill="%s"/><path d="M%d 68v16" stroke="%s" stroke-width="3"/>' % (x, PALE[l], x + 2, LINE[l]), tx(x + 30, 82, l, 15, 700, LINE[l])]
        x += {'low': 74, 'medium': 104, 'high': 82, 'xhigh': 90, 'max': 80}[l]
    marks = []
    ticks, y = (2, 5, 10, 20, 50, 100, 200), 134
    o += [tx(X(v), y, '%d s' % v, 14, 700, '#16161a', 'start' if v == 2 else 'end' if v == 200 else 'middle') for v in ticks]
    y += 12
    for m in MODELS:
        o.append(tx(14, y + 20, m.capitalize(), 19, 700))
        if m == 'haiku':
            o.append(tx(80, y + 20, 'not drawn: too many runs never got there.' if kind != 'reply' else 'not drawn: its times jump about too much.', 15, 600, RED))
            y += 42
            continue
        y += 26
        for block, _ in BLOCKS:
            n = {l: need[m, block, l][kind] for l in LEVELS}
            o += [tx(14, y + 15, block, 15, 600, SOFT)] + colours(n, X1, y + 21, 28, 200)
            marks.append((y + 35, ([l for l in LEVELS if n[l] <= 20] or [None])[-1]))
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
    step = lambda x, yy, n: ['<circle cx="%.1f" cy="%.1f" r="12" fill="#16161a"/>' % (x, yy), tx(x, yy + 6, n, 16, 700, '#fff', 'middle')]
    o += ['<path d="M%.1f 140V%d" stroke="#16161a" stroke-width="3"/>' % (X(20), marks[-1][0] + 14)] + step(X(20), 106, '1') + step(X(20), 158, '2')
    for yy, l in marks:
        o += ['<rect x="%.1f" y="%.1f" width="%d" height="24" rx="12" fill="#fff" stroke="%s" stroke-width="2"/>' % (X(20) + 9, yy - 12, 24 + 11 * len(l or 'none'), LINE[l] if l else RED), tx(X(20) + 20, yy + 6, l or 'none', 16, 700, LINE[l] if l else RED)]
    o += step(X(20) - 1, marks[0][0], '3')
    for k, (n, t) in enumerate((('1', 'You can wait 20 seconds: find them on top.'), ('2', 'Go straight down.'), ('3', 'The colour there: the highest level that fits.'))):
        o += step(28, y + 8 + k * 30, n) + [tx(50, y + 14 + k * 30, t, 16, 600)]
    y += 92
    o += [tx(14, y + 12, 'It fits when four of five runs are in time. Cut in at half of the task.', 14, 400, SOFT), tx(14, y + 32, 'Calculated by the formula, not counted; this part not tested on new runs.' if kind != 'reply' else 'Calculated by the formula, not counted.', 14, 400, SOFT)]
    save(name, 560, y + 48, title, o)
    print(name, {k: round(v[kind], 1) for k, v in need.items()})


SPLITS = (('When you cut in', 'share', ((.125, 'at 1/8'), (.25, 'at 1/4'), (.5, 'at half'), (.75, 'at 3/4'))),
          ('Which task', 'task', (('walk', 'the walk'), ('multiply', 'multiply'), ('route', 'the route'))),
          ('How your words got in', 'way', None),
          ('The note around them', 'text', ((0, 'bare words'), (1, 'with note'))))
SHORT = {'plugin': 'plugin hard', 'key': 'send now', 'escape': 'Escape', 'enter': 'Steering', 'plugin-gentle': 'plugin gentle', 'monitor': 'Monitor'}


def advanced(name, value, title, sub, nothing):
    """Every run as a dot: once all together with the three signs, then the same dots split by what differed between them."""
    W, LAST, A, AW, C, CW, LW, ROW = 1500, 120, 100, 300, 430, 266, 88, 66
    X = lambda v, x, w: x + 8 + (w - 16) * math.log(max(v, 1)) / math.log(LAST)
    PW = CW - LW - 8
    middle = lambda g: g[(len(g) - 1) // 2] if len(g) % 2 else (g[len(g) // 2 - 1] + g[len(g) // 2]) / 2
    dot = lambda x, y, r, l, tip='': '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" fill-opacity=".75" stroke="#fff" stroke-width="1"><title>%s</title></circle>' % (x, y, r, LINE[l], tip)
    dia = lambda x, y, q: '<path d="M%.1f %.1fl%d %dl-%d %dl-%d -%dz" fill="#fff" stroke="#16161a" stroke-width="2"/>' % (x, y - q, q, q, q, q, q, q)
    ring = lambda x, y, q: '<circle cx="%.1f" cy="%.1f" r="%d" fill="none" stroke="#16161a" stroke-width="3"/>' % (x, y, q)
    o = [tx(20, 40, title, 28, 700), tx(20, 72, sub, 17), '<rect x="14" y="92" width="%d" height="142" rx="10" fill="#fff" stroke="#16161a" stroke-width="2"/>' % (W - 28),
         tx(32, 124, 'Why does one run take longer than another?', 21, 700), tx(32, 152, 'On the left all runs of a row. To the right the same runs again, split by one thing that differed between them.', 17),
         tx(32, 184, 'Diamonds at different places: this thing counts.', 17, 700), tx(560, 184, 'Diamonds below each other: it does not.', 17, 700),
         dot(42, 211, 6, 'medium'), tx(58, 217, 'one run', 16), dia(160, 211, 8), tx(178, 217, 'middle run', 16), ring(306, 211, 9), tx(324, 217, '4 of 5 runs were done by then', 16), tx(586, 217, '✕', 18, 700, RED), tx(608, 217, 'never: ' + nothing, 16)]
    y, total = 262, 0
    for m in MODELS:
        o += ['<path d="M20 %dH%d" stroke="#16161a" stroke-width="3"/>' % (y, W - 20), tx(20, y + 34, {'opus': 'Opus 5.6', 'sonnet': 'Sonnet 5.6', 'haiku': 'Haiku 5.5'}[m], 25, 700)]
        y += 52
        for block, ways in BLOCKS:
            own = [r for r in runs if r['model'] == m and r['way'] in ways]
            total += len(own)
            logs = {l: [math.log(max(.3, value(r))) for r in own if r['level'] == l and value(r) < NEVER] for l in LEVELS}
            rest = [(r, math.log(max(.3, value(r))) - sum(logs[r['level']]) / len(logs[r['level']])) for r in own if value(r) < NEVER]
            all_ = sum(v * v for _, v in rest)
            o += [tx(20, y + 24, block, 21, 700), tx(A + 120, y + 24, 'All runs', 17, 700)]
            told, lose = [], []
            for k, (head, key, lanes) in enumerate(SPLITS):
                lanes = lanes or [(w, SHORT[w]) for w in ways]
                parts = [[v for r, v in rest if r[key] == q] for q, _ in lanes]
                share = [sum(value(r) == NEVER for r in own if r[key] == q) / sum(r[key] == q for r in own) for q, _ in lanes]
                lose.append(max(share) - min(share) >= .35)
                told.append(sum(len(p) * (sum(p) / len(p)) ** 2 for p in parts if p) / all_)
            for k, (head, key, lanes) in enumerate(SPLITS):
                x, big = C + k * CW, told[k] >= .3 or lose[k]
                some = told[k] >= .125 or lose[k]
                word = 'decides if it comes at all' if lose[k] else 'counts a lot' if big else 'counts a little' if some else 'no clear effect'
                o += ['<rect x="%d" y="%d" width="%d" height="%d" rx="8" fill="%s"/>' % (x, y + 4, CW - 6, 60 + 5 * ROW, '#fff3c4' if big else '#fffbe8' if some else '#fff'),
                      tx(x + 8, y + 24, head, 17, 700, '#16161a' if some else SOFT), tx(x + 8, y + 43, word, 15, 700 if some else 400, '#8a5a00' if some else SOFT)]
            y += 60
            for x, w in [(A, AW)] + [(C + k * CW + LW, PW) for k in range(4)]:
                o += [tx(X(v, x, w), y, '%d s' % v if v in (1, 120) and w > 200 else '%d' % v, 13, 400, SOFT, 'middle') for v in (1, 3, 10, 30, 120)]
                o += ['<path d="M%.1f %dV%d" stroke="#16161a" stroke-opacity=".13"/>' % (X(v, x, w), y + 6, y + 4 + 5 * ROW) for v in (1, 3, 10, 30, 120)]
            y += 6
            for l in LEVELS:
                g = sorted((r for r in own if r['level'] == l), key=value)
                mid, vs = y + ROW / 2, [value(r) for r in g]
                o += ['<path d="M20 %dH%d" stroke="#d4d4da"/>' % (y, W - 20), tx(A - 8, mid + 6, l, 17, 700, LINE[l], 'end')]
                fin = [v for v in vs if v < NEVER]
                o.append('<path d="M%.1f %.1fv14M%.1f %.1fH%.1fv-7v14" stroke="%s" stroke-width="2" fill="none"/>' % (X(fin[0], A, AW), mid - 7, X(fin[0], A, AW), mid, X(min(fin[-1], LAST), A, AW), LINE[l]))
                for i, r in enumerate(g):
                    if value(r) <= LAST:
                        o.append(dot(X(value(r), A, AW), mid + (-9, 0, 9)[i % 3], 5, l, '%s: %.1f s' % (r['file'], value(r))))
                four = vs[math.ceil(.8 * len(vs)) - 1]
                if middle(vs) <= LAST:
                    o.append(dia(X(middle(vs), A, AW), mid, 8))
                if four <= LAST:
                    o += [ring(X(four, A, AW), mid, 10)]
                o.append(tx(X(min(four, LAST), A, AW) + (0 if four < LAST else -4), y + ROW - 4, 'never' if four == NEVER else '%.0f s' % four, 13, 700, RED if four == NEVER else '#16161a', 'middle' if four < LAST else 'end'))
                for k, (head, key, lanes) in enumerate(SPLITS):
                    lanes = lanes or [(w, SHORT[w]) for w in ways]
                    x, h, spots = C + k * CW + LW, (ROW - 8) / len(lanes), []
                    for j, (q, label) in enumerate(lanes):
                        yy, vv = y + 4 + h * (j + .5), [value(r) for r in g if r[key] == q]
                        o.append(tx(x - 4, yy + 4.5, label, 12.5, 400, SOFT, 'end'))
                        lost = sum(v > LAST for v in vv)
                        for r in g:
                            if r[key] == q and value(r) <= LAST:
                                o.append(dot(X(value(r), x, PW), yy, 4, l, '%s: %.1f s' % (r['file'], value(r))))
                        never = sum(v == NEVER for v in vv)
                        if never:
                            o.append(tx(x + PW + 2, yy + 5, '✕' * never, 11, 700, RED, 'end'))
                        if vv and middle(vv) <= LAST:
                            spots.append((X(middle(vv), x, PW), yy))
                    o.append('<path d="M%s" stroke="#16161a" stroke-width="1.5" fill="none"/>' % 'L'.join('%.1f %.1f' % p for p in spots))
                    o += [dia(px, py, 5) for px, py in spots]
                y += ROW
            y += 30
        y += 4
    o += [tx(20, y + 4, 'Measured, not calculated. Each step to the right is a multiple. In the narrow columns a diamond often stands for only three or four runs: look at whole columns, not at one diamond.', 15, 400, SOFT),
          tx(20, y + 27, 'A run without %s counts as “never” (✕). “Counts a lot”: this thing explains at least 30 %% of the differences inside the rows; “a little”: at least 12.5 %%. The rest may be chance.' % {'no reply': 'a spoken reply', 'no result': 'a right result', 'not both': 'both'}[nothing], 15, 400, SOFT),
          tx(20, y + 50, '%d runs. Not in it: 14 more, in which the agent had finished before it was interrupted. We made this split after we had the data: an idea to test, not a proof.' % total, 15, 400, SOFT)]
    save(name, W, y + 70, title, o)
    print(name, 'runs', total)


reply = lambda r: r.get('first') or NEVER
work = lambda r: r['number_after'] if r.get('number_after') and r.get('right') else NEVER
need = in_time()
simple('reply-fits.svg', 'reply', 'I want a reply. How much thinking can I afford?', 'Seconds from the cut until the first word of the reply.', need)
simple('work-fits.svg', 'work', 'I want the old work. How much thinking can I afford?', 'Seconds from the cut until the old work is complete.', need)
simple('both-fits.svg', 'both', 'I want both. How much thinking can I afford?', 'Seconds from the cut until everything is done.', need)
advanced('reply-all.svg', reply, 'Only a reply: every run', 'Seconds from the cut until the first word of a reply. The words reached the agent in one of six ways.', 'no reply')
advanced('work-all.svg', work, 'Only the old work: every run', 'Seconds from the cut until the old work is complete, with the right result.', 'no result')
advanced('both-all.svg', lambda r: max(reply(r), work(r)), 'Everything done: every run', 'Seconds from the cut until both are there, the first word of a reply and the right result of the old work. The later of the two counts.', 'not both')
for l in ('xhigh', 'max'):
    v = sorted(r['number_after'] for r in runs if (r['model'], r['level']) == ('sonnet', l) and r['way'] in HARD and r.get('number_after'))
    print('sonnet', l, 'stopped, seconds from the cut to the result, measured', [round(q, 1) for q in v])
