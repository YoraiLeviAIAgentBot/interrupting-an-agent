"""The pictures for the three wishes of question 5.   (needs numpy)     python3 wishes.py KIT RESULTS GALLERY

reply-fits.svg, work-fits.svg, both-fits.svg       simple: the highest thinking level that fits into your seconds, cut in at half.
reply-all.svg, work-all.svg, both-all.svg       the same for each moment of the cut, with every run of the big round as a dot.
Colours: calculated by the formula (four of five new runs are in time). Dots, diamonds, rings: counted. The first ten seconds are wide, the rest up to sixty is squeezed.
The wishes were looked at after the data; they were not planned. Runs without a reply or a right result count as "never", they are not left out.
"""
import json, math, sys
sys.path.insert(0, sys.argv[1])
from bars import fits, in_time as four_of_five, load, HARD, LEVELS, MODELS, TASKS, WAYS
RES, OUT = sys.argv[2] + '/', sys.argv[3] + '/'
LINE = {'low': '#1c8a4b', 'medium': '#1479b8', 'high': '#7a3fc4', 'xhigh': '#c96a00', 'max': '#c01f36'}
PALE = {None: '#f0f0f3', 'low': '#cdeeda', 'medium': '#cbe6f8', 'high': '#e4d6f7', 'xhigh': '#ffe2bd', 'max': '#fbd0d5'}
RED, SOFT, NEVER = '#c2410c', '#45454d', float('inf')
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
    return {k[:3]: v for k, v in by_moment().items() if k[3] == .5}


ADVICE = {      # what to do with ten seconds, cut in at half
    'reply': dict(opus='→ Stop it. Within 10 seconds every thinking level fits.', sonnet='→ Stop it. Within 10 seconds every thinking level fits.', haiku='→ Stop it, at low or medium: within 10 seconds.'),
    'work': dict(opus='→ Let it finish, thinking up to high.', sonnet='→ Let it finish, thinking at low.', haiku='→ Let it finish, and do something else meanwhile.'),
    'both': dict(opus='→ Let it finish, thinking at low or medium.', sonnet='→ Let it finish, thinking at low.', haiku='→ Let it finish, and do something else meanwhile.')}


def simple(name, kind, title, sub, need):
    can = {'reply': 5, 'work': 10, 'both': 10}[kind]
    X = lambda v: 14 + (36 * v if v <= 10 else 370 + 162 * (min(v, 60) - 10) / 50)
    X1 = lambda v: 14 if v == 1 else X(v)
    o, x = [tx(14, 28, title, 18, 700), tx(14, 53, sub, 15, 400, SOFT)], 14
    for l in LEVELS:
        o += ['<rect x="%d" y="68" width="24" height="16" rx="3" fill="%s"/><path d="M%d 68v16" stroke="%s" stroke-width="3"/>' % (x, PALE[l], x + 2, LINE[l]), tx(x + 30, 82, l, 15, 700, LINE[l])]
        x += {'low': 74, 'medium': 104, 'high': 82, 'xhigh': 90, 'max': 80}[l]
    marks, hide, halo = [], [], []
    ticks, y = (0, 2, 4, 6, 8, 10, 30, 60), 134
    o += [tx(X(v), y, '%d s' % v, 14, 700, '#16161a', 'start' if v == 0 else 'end' if v == 60 else 'middle') for v in ticks]
    y += 12
    for m in MODELS:
        o.append(tx(14, y + 20, m.capitalize(), 19, 700))
        if m == 'haiku':
            halo.append(tx(82, y + 20, 'only rough: its times jump about', 15, 600, RED).replace('<text ', '<text stroke="#fff" stroke-width="6" paint-order="stroke" '))
        y += 26
        for block, _ in BLOCKS:
            n = {l: need[m, block, l][kind] for l in LEVELS}
            o += [tx(14, y + 15, block, 15, 600, SOFT)] + colours(n, X1, y + 21, 28, 60)
            marks.append((y + 35, ([l for l in LEVELS if n[l] < can] or [None])[-1]))
            never = [l for l in LEVELS if n[l] == NEVER]
            if never:
                o.append(tx(20, y + 40, ', '.join(never) + ': too often never', 14, 600, RED))
            hide.append(y + 21)
            y += 56
        halo.append(tx(14, y + 14, ADVICE[kind][m], 15, 700, '#1c6b41').replace('<text ', '<text stroke="#fff" stroke-width="6" paint-order="stroke" '))
        y += 36
    o += ['<path d="M%.1f 140V%d" stroke="#16161a" stroke-opacity=".16"/>' % (X(v), y - 12) for v in ticks]
    step = lambda x, yy, n: ['<circle cx="%.1f" cy="%.1f" r="12" fill="#16161a"/>' % (x, yy), tx(x, yy + 6, n, 16, 700, '#fff', 'middle')]
    o += ['<rect x="%.1f" y="%d" width="%.1f" height="28" fill="#fff"/>' % (X(10) + 1.5, h, 8.5) for h in hide] + ['<path d="M%.1f 140V%d" stroke="#16161a" stroke-width="2" stroke-dasharray="5 4"/>' % (X(10), marks[-1][0] + 14), tx(X(60), 114, 'too long, squeezed', 14, 600, RED, 'end')]
    o += ['<path d="M%.1f 140V%d" stroke="#16161a" stroke-width="3"/>' % (X(can), marks[-1][0] + 14)] + step(X(can), 106, '1') + step(X(can), 158, '2')
    o += halo
    for yy, l in marks:
        wide = 24 + 11 * len(l or 'none')
        at, up = X(can) + 9 if can < 6 else X(can) - 15 - wide, yy - 26
        o += ['<rect x="%.1f" y="%.1f" width="%d" height="22" rx="11" fill="#fff" stroke="%s" stroke-width="2"/>' % (at, up - 11, wide, LINE[l] if l else RED), tx(at + 11, up + 5, l or 'none', 16, 700, LINE[l] if l else RED)]
    o += step(X(can) - 1, marks[0][0], '3')
    for k, (n, t) in enumerate((('1', 'You can wait %d seconds: find them on top.' % can), ('2', 'Go straight down.'), ('3', 'The colour there: the highest level that fits.'))):
        o += step(28, y + 8 + k * 30, n) + [tx(50, y + 14 + k * 30, t, 16, 600)]
    y += 92
    if kind == 'both':
        o.append(tx(14, y + 12, 'You cut in right at the start? Stop it: the reply comes quickly, and the', 14, 600))
        o.append(tx(14, y + 32, 'work is done hardly later. Not with Opus at max, and not with Haiku.', 14, 600))
        y += 46
    o += [tx(14, y + 12, 'It fits when four of five runs are in time. Cut in at half of the task.', 14, 400, SOFT), tx(14, y + 32, 'Calculated by the formula, not counted; this part not tested on new runs.' if kind != 'reply' else 'Calculated by the formula, not counted.', 14, 400, SOFT)]
    save(name, 560, y + 48, title, o)
    print(name, {k: round(v[kind], 1) for k, v in need.items()})


MOMENTS = ((.125, '1/8'), (.25, '1/4'), (.5, 'half'), (.75, '3/4'))


def by_moment():
    """The same rule as in_time, for each moment of the cut: after how many seconds has the wish come true in four of five?"""
    need = {}
    for m in MODELS:
        f = fits(runs, m)
        for name, ways in BLOCKS:
            kind = 'hard' if ways == HARD else 'soft'
            for l in LEVELS:
                b = bars['%s %s %s' % (m, l, kind)]
                for share in [q for q, _ in MOMENTS] + [None]:
                    first, done = four_of_five(f, kind, time, m, l, ways, share or tuple(q for q, _ in MOMENTS))
                    if b['finished'] < .8 * b['runs']:
                        done = NEVER                              # fewer than four of five runs brought a right result
                    need[m, name, l, share] = dict(reply=max(first, .1), work=max(done, .1), both=max(first, done))
    return need


def big(name, kind, value, title, sub, nothing, need):
    """The big picture of a wish, in the form of the time budget: for each moment of the cut one coloured bar, the real runs on top."""
    W, PW, LAST, H = 1570, 1240, 60, 104
    o, x = [tx(20, 40, title, 28, 700), tx(20, 72, sub, 18), tx(20, 116, 'How to read it: find your seconds, go straight down. The colour there is the highest thinking level that fits.', 19, 700)], 20
    for l in LEVELS:
        o += ['<rect x="%d" y="134" width="30" height="22" fill="%s"/>' % (x, PALE[l]), '<path d="M%d 134v22" stroke="%s" stroke-width="4"/>' % (x, LINE[l]), tx(x + 38, 151, l, 18, 700, LINE[l])]
        x += 62 + 11 * len(l)
    o += ['<circle cx="28" cy="180" r="5" fill="#16161a"/>', tx(42, 186, 'one real run', 17), '<path d="M168 172l8 8l-8 8l-8 -8z" fill="#fff" stroke="#16161a" stroke-width="2"/>', tx(184, 186, 'the middle run', 17), '<circle cx="330" cy="180" r="8" fill="none" stroke="#16161a" stroke-width="2.5"/>', tx(346, 186, '4 of 5 of all runs were done by then', 17), tx(668, 186, '+2', 17, 700), tx(698, 186, 'two more runs came later', 17), tx(925, 186, '→ 71 s', 17, 700), tx(992, 186, 'this level fits only then', 17), tx(1205, 186, '✕', 17, 700, RED), tx(1227, 186, 'a run with %s' % {'no reply': 'no reply', 'no result': 'no right result', 'not both': 'one of the two missing'}[nothing], 17)]
    y, seen = 212, 0
    for m in MODELS:
        o += ['<path d="M20 %dH%d" stroke="#16161a" stroke-width="3"/>' % (y, W - 20), tx(20, y + 36, {'opus': 'Opus 5.6', 'sonnet': 'Sonnet 5.6', 'haiku': 'Haiku 5.5'}[m], 25, 700)] + ([tx(20, y + 60, 'only rough', 16, 700, RED)] if m == 'haiku' else [])
        for block, ways in BLOCKS:
            x0 = 210
            X = lambda v: x0 + (84 * v if v <= 10 else 854 + 7.72 * (min(v, 60) - 10))
            o += [tx(x0, y + 36, block, 25, 700)] + [tx(X(v), y + 58, '%d s' % v if v else 'cut', 15, 400, SOFT, 'middle') for v in list(range(0, 11)) + [20, 30, 40, 50, 60]] + [tx(x0 + PW, y + 36, 'too long to wait, squeezed', 17, 600, RED, 'end')]
            for k, (share, label) in enumerate(((None, 'any time'),) + MOMENTS):
                top = y + 68 + k * (H + 22)
                pick = {l: sorted((r for r in runs if (r['model'], r['level']) == (m, l) and share in (None, r['share']) and r['way'] in ways), key=value) for l in LEVELS}
                n = {l: need[m, block, l, share][kind] for l in LEVELS}
                if True:
                    o += [tx(20, top + 42, 'You cut in at' if share else 'All together', 16, 400, SOFT), tx(20, top + 68, label, 24, 700)]
                edges = sorted(v for v in n.values() if v < LAST)
                o.append('<rect x="%d" y="%d" width="%d" height="%d" fill="%s"/>' % (x0, top, PW, H, PALE[None]))
                for a, b in zip(edges, edges[1:] + [LAST]):
                    o.append('<rect x="%.1f" y="%d" width="%.1f" height="%d" fill="%s"/>' % (X(a), top, X(b) - X(a), H, PALE[[l for l in LEVELS if n[l] <= a][-1]]))
                o += ['<path d="M%.1f %dv%d" stroke="#16161a" stroke-opacity=".1"/>' % (X(v), top, H) for v in list(range(1, 10)) + [20, 30, 40, 50]] + ['<rect x="%.1f" y="%d" width="12.5" height="%d" fill="#fff"/><path d="M%.1f %dv%d" stroke="#16161a" stroke-width="2" stroke-dasharray="6 4"/>' % (X(10) + 1.5, top, H, X(10) + 7, top - 4, H + 8)]
                put = -99
                for i, l in enumerate(LEVELS):
                    mid = top + 12 + i * 20
                    g = pick[l]
                    if n[l] < LAST:
                        o.append('<path d="M%.1f %dv%d" stroke="%s" stroke-width="3"/>' % (X(n[l]), top, H, LINE[l]))
                    got = [value(r) for r in g if value(r) < NEVER]
                    if got and got[0] < LAST:
                        o.append('<path d="M%.1f %dH%.1f" stroke="%s" stroke-width="2"/>' % (X(got[0]), mid, X(min(got[-1], LAST)), LINE[l]))
                    for r in g:
                        if value(r) <= LAST:
                            seen += share is not None
                            o.append('<circle cx="%.1f" cy="%d" r="5" fill="%s" stroke="#fff"><title>%s: %.1f s</title></circle>' % (X(value(r)), mid, LINE[l], r['file'], value(r)))
                    vs = [value(r) for r in g]
                    mean = (vs[(len(vs) - 1) // 2] + vs[len(vs) // 2]) / 2
                    if mean <= LAST and len(vs) > 2:
                        o.append('<path d="M%.1f %dl7 7l-7 7l-7 -7z" fill="#fff" fill-opacity=".9" stroke="%s" stroke-width="2.5"/>' % (X(mean), mid - 7, LINE[l]))
                    ring = vs[math.ceil(.8 * len(vs)) - 1]
                    if ring <= LAST and not share:
                        o.append('<circle cx="%.1f" cy="%d" r="9" fill="none" stroke="#16161a" stroke-width="2.5"/>' % (X(ring), mid))
                    far, never = sum(v > LAST for v in got), len(g) - len(got)
                    if LAST <= n[l] < NEVER:
                        o.append(tx(W - 20, mid + 5, '→ %.0f s' % n[l], 15, 700, LINE[l], 'end'))
                    if far or never:
                        o.append('<text x="%.1f" y="%d" style="font:700 15px system-ui,sans-serif"><tspan fill="%s">%s</tspan><tspan fill="%s">%s</tspan></text>' % (x0 + PW + 6, mid + 5, LINE[l], '+%d ' % far if far else '', RED, ('✕' * never if never < 3 else '✕%d' % never)))
                for v, l in sorted((v, l) for l, v in n.items() if v < LAST):
                    put = max(put + 32, X(v))
                    o.append(tx(put, top + H + 15, '%.1f' % v if v < 10 else '%.0f' % v, 14, 700, LINE[l], 'middle'))
            y += 68 + 5 * (H + 22) + 16
    o += [tx(20, y + 6, 'Dots, diamonds and rings: real runs of the big experiment, counted. Colours: calculated by the formula. What came later than 60 seconds stands at the right edge.', 16, 400, SOFT),
          tx(20, y + 30, 'For this wish the formula was not tested on new runs, and we looked at it only after we had the data.' if kind != 'reply' else 'The formula was tested on new runs: good for Opus, good for a stopped Sonnet, not good for Haiku.', 16, 400, SOFT)]
    save(name, W, y + 50, title, o)
    print(name, 'dots', seen, {k: round(v[kind]) for k, v in need.items() if k[0] == 'opus' and v[kind] < NEVER})


reply = lambda r: r.get('first') or NEVER
work = lambda r: r['number_after'] if r.get('number_after') and r.get('right') else NEVER
need = in_time()
simple('reply-fits.svg', 'reply', 'I want a reply. How much thinking can I afford?', 'Seconds from the cut until the first word of the reply.', need)
simple('work-fits.svg', 'work', 'I want the old work. How much thinking can I afford?', 'Seconds from the cut until the old work is complete.', need)
simple('both-fits.svg', 'both', 'I want both. How much thinking can I afford?', 'Seconds from the cut until everything is done.', need)
need = by_moment()
big('reply-all.svg', 'reply', reply, 'I want a reply. How much thinking can I afford, and when?', 'Seconds from the cut until the first word of the reply.', 'no reply', need)
big('work-all.svg', 'work', work, 'I want the old work. How much thinking can I afford, and when?', 'Seconds from the cut until the old work is complete, with the right result.', 'no result', need)
big('both-all.svg', 'both', lambda r: max(reply(r), work(r)), 'I want both. How much thinking can I afford, and when?', 'Seconds from the cut until everything is done: the reply is there, and the old work is complete.', 'not both', need)
for l in ('xhigh', 'max'):
    v = sorted(r['number_after'] for r in runs if (r['model'], r['level']) == ('sonnet', l) and r['way'] in HARD and r.get('number_after'))
    print('sonnet', l, 'stopped, seconds from the cut to the result, measured', [round(q, 1) for q in v])
