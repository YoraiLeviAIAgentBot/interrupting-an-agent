"""The time budget as one still picture: find your seconds, go straight down, read the highest thinking level that fits.

  python3 budget_map.py ../results/main.jsonl ../gallery/time-budget.svg                  the picture
  python3 budget_map.py ../results/main.jsonl ../gallery/how-a-bar-is-made.svg --how      how one of its bars comes about
  python3 budget_map.py ../results/main.jsonl ../gallery/time-budget-runs.md --table      every dot with its recording

A level fits from the moment when 4 of 5 runs had answered in time, and as our rule expects. The bars of plugin, key and Escape
show only the runs made with that way in, as measured. "Optimal, zero cost" shows the model's own time in all runs.
Asked for after the results were seen; not part of plan.md.
"""
import json, math, random, sys
from analysis import LEVELS, MODELS, NEVER, SENTENCES, correlation, first, median, ranks

NAME = {'opus': 'Opus 5.6', 'sonnet': 'Sonnet 5.6', 'haiku': 'Haiku 5.5', 'plugin': 'Plugin: hard', 'key': 'Steering: send now', 'escape': 'Escape, then send', 'zero': 'Optimal, zero cost'}
SAID = {'how far': 'A question: “Wait, how far are you?”', 'leave': 'An order: “Leave that”'}


WAYIN = '#3d3d4a'
HALO = ' paint-order="stroke" stroke="#ffffff" stroke-opacity=".8" stroke-width="4"'
DOT = {'low': '#1c8a4b', 'medium': '#1479b8', 'high': '#7a3fc4', 'xhigh': '#c96a00', 'max': '#c01f36'}
PALE = {None: '#f0f0f3', 'low': '#cdeeda', 'medium': '#cbe6f8', 'high': '#e4d6f7', 'xhigh': '#ffe2bd', 'max': '#fbd0d5'}


SITUATION = {'how far': ('The agent is in the middle of a long multiplication. Somebody cuts in and wants to know how far it is.', 'What we expect: it answers aloud, and then goes on calculating by itself.'),
             'leave': ('The same multiplication. Somebody cuts in and says that it is not needed any more.', 'What we expect: it says so aloud, and stops calculating.')}
MEANS = (('Plugin: hard', 'A small add-on inside Claude Code. It stops the running thought itself and hands the new words over. Nobody types anything.'),
         ('Steering: send now', 'The words are typed like any message. Enter, then Ctrl+X Ctrl+S: they go in at once and don’t wait for a gap.'),
         ('Escape, then send', 'First the Escape key stops the agent. Then the words are typed and sent with Enter.'),
         ('Optimal, zero cost', 'An ideal way in that takes no time at all. It doesn’t exist; it shows what the model alone needs.'),
         ('Only the way in', 'The other half: how long the way in alone takes. Its sixth line puts all five levels together. It looks like each single one: the level makes no visible difference.'))
BARS = ('zero', 'plugin', 'key', 'escape')


def dots_of(rows, m, l, s, w):
    """The runs of one level in one bar: (seconds, as expected). Zero cost: the model's own time in all runs. Otherwise: as measured."""
    g = [r for r in rows if (r['model'], r['level'], r['sentence']) == (m, l, s) and w in ('zero', r['way'])]
    return sorted((NEVER if r['silent'] else first(r) - (r['request_after'] if w == 'zero' else 0), r['right'] is True) for r in g)


def share(rows, w, **k):
    """The way in: its seconds (median), and its part of the whole wait in percent (median over the runs)."""
    g = [r for r in rows if r['way'] == w and all(r[a] == b for a, b in k.items())]
    return median([r['request_after'] for r in g]), median([0 if r['silent'] else 100 * r['request_after'] / first(r) for r in g])


def apart(xs, gap=33):
    """Places for numbers that would stand on each other: a group stays centred on its own middle."""
    groups = [[x] for x in xs]
    while True:
        spans = [(sum(g) / len(g) - gap * (len(g) - 1) / 2, sum(g) / len(g) + gap * (len(g) - 1) / 2) for g in groups]
        k = next((i for i in range(len(groups) - 1) if spans[i + 1][0] - spans[i][1] < gap), None)
        if k is None:
            return [a + gap * i for (a, _), g in zip(spans, groups) for i in range(len(g))]
        groups[k:k + 2] = [groups[k] + groups[k + 1]]


def edge(runs):
    """From here on the level fits: four of five runs in time, and as expected."""
    v, k = [q for q, ok in runs if ok], math.ceil(.8 * len(runs) - 1e-9)
    return v[k - 1] if len(v) >= k else NEVER


def main(src, out):
    rows = [r for r in map(json.loads, open(src)) if 'right' in r and r.get('request_after') is not None and (r['silent'] or first(r) >= r['request_after'])]
    W, LEFT, S, END, LANE, BAR, ROW, y = 1890, 490, 112, 10, 25, 130, 242, 442
    t = lambda x, y, s, size=15, more='': '<text x="%.1f" y="%.1f" font-size="%s" %s>%s</text>' % (x, y, size, more, s)
    bold, mid, right = 'font-weight="700"', 'text-anchor="middle"', 'text-anchor="end"'
    X, o = lambda v: LEFT + v * S, []
    print('| Said | Model | Way in | %s |\n|---|---|---|%s' % (' | '.join(LEVELS), '---|' * 5))
    for s in SENTENCES:
        o.append(t(20, y + 6, SAID[s], 22, bold))
        for line in SITUATION[s]:
            y += 24
            o.append(t(20, y + 6, line, 16, 'fill="#33333c"'))
        y += 46
        for v in range(END + 1):
            o.append(t(X(v), y + 14, '%d s' % v, 15, mid + ' ' + bold))
        P = lambda v: 205 + 2.9 * v                               # the small chart on the left: percent of the wait
        o += [t(P(35), y - 8, 'How much of the wait is the way in?', 15, mid + ' %s fill="%s"' % (bold, WAYIN)), t(LEFT - 24, y + 14, 'middle run', 13, right + ' fill="%s"' % WAYIN)]
        o += [t(P(v), y + 14, '%d %%' % v, 13, mid + ' font-weight="600"') for v in (0, 25, 50)]
        o.append(t(X(5), y - 8, 'seconds until the first word', 15, mid + ' ' + bold))
        y += 24
        top, bars, dots = y, [], []
        for m in MODELS:
            bars += [t(20, y + 20, NAME[m], 19, bold)]
            y += 30
            for w in BARS:
                runs = {l: dots_of(rows, m, l, s, w) for l in LEVELS}
                need = {l: edge(runs[l]) for l in LEVELS}
                print('| %s | %s | %s | %s |' % (SAID[s], NAME[m], NAME[w], ' | '.join('never' if v == NEVER else '%.1f s' % v for v in need.values())))
                steps, best = [(0, None)], -1
                for v, i in sorted((need[l], i) for i, l in enumerate(LEVELS)):
                    if i > best and v < END:
                        best = i
                        steps.append((v, LEVELS[i]))
                sec = 0 if w == 'zero' else share(rows, w, model=m, sentence=s)[0]
                bars += [t(180, y + BAR / 2 + 2, NAME[w], 16, right + ' ' + bold), t(180, y + BAR / 2 + 22, '%.1f s way in' % sec if sec else 'no way in', 13, right + ' fill="%s"' % WAYIN)]
                bars.append('<rect x="%.1f" y="%d" width="%.1f" height="%d" fill="#f0f0f3"/>' % (P(0), y, P(70) - P(0), BAR))
                bars += ['<path d="M%.1f %dv%d" stroke="#16161a" stroke-opacity=".28"/>' % (P(v), y, BAR) for v in (0, 25, 50)]
                if not sec:
                    bars.append(t(P(35), y + BAR / 2 + 5, '0 %', 16, mid + ' %s fill="%s"' % (bold, WAYIN)))
                for i, l in enumerate(LEVELS if sec else ()):
                    at = y + 15 + i * LANE
                    v = sorted(100 * r['request_after'] / first(r) for r in rows if (r['model'], r['level'], r['sentence'], r['way']) == (m, l, s, w) and not r['silent'])
                    dots += [bracket(P(v[0]), P(v[-1]), at, DOT[l], 10)] + ['<circle cx="%.1f" cy="%d" r="3.6" fill="%s" stroke="#ffffff" stroke-width=".8"/>' % (P(q), at, DOT[l]) for q in v]
                    dots += [middle_mark(P(median(v)), at),
                             t(P(v[0]) - 5, at + 5, '%.0f%%' % v[0], 13, right + HALO + ' fill="%s"' % DOT[l]), t(P(v[-1]) + 5, at + 5, '%.0f%%' % v[-1], 13, HALO + ' fill="%s"' % DOT[l]),
                             t(LEFT - 14, at + 5, '%.0f %%' % median(v), 15, right + ' %s fill="%s"' % (bold, DOT[l]))]
                for (a, l), (b, _) in zip(steps, steps[1:] + [(END, None)]):
                    bars.append('<rect x="%.1f" y="%d" width="%.1f" height="%d" fill="%s"/>' % (X(a), y, (b - a) * S, BAR, PALE[l]))
                    if l:
                        bars.append('<path d="M%.1f %dv%d" stroke="%s" stroke-width="3"/>' % (X(a), y, BAR, DOT[l]))
                if sec:
                    bars += ['<rect x="%d" y="%d" width="%.1f" height="%d" fill="#c3c3d0"/>' % (LEFT, y, sec * S, BAR),
                             '<path d="M%.1f %dv%d" stroke="%s" stroke-width="3"/>' % (X(sec), y, BAR, WAYIN)]
                    took = [[r['request_after'] for r in rows if (r['model'], r['level'], r['sentence'], r['way']) == (m, l, s, w)] for l in LEVELS]
                    for i, g in enumerate(took):
                        at = y + 15 + i * LANE
                        dots += [bracket(X(min(g)), X(max(g)), at, WAYIN, 10), t(X(min(g)) - 5, at + 5, '%.1f' % min(g), 13, right + HALO + ' fill="%s"' % WAYIN), t(X(max(g)) + 5, at + 5, '%.1f' % max(g), 13, HALO + ' fill="%s"' % WAYIN)]
                        dots += ['<circle cx="%.1f" cy="%d" r="3.6" fill="%s" stroke="#ffffff" stroke-width=".8"/>' % (X(v), at, WAYIN) for v in g]
                    bars.append(t(X(sec), y + BAR + 17, '%.1f' % sec, 15, mid + ' %s fill="%s"' % (bold, WAYIN)))
                a, l = steps[-1]
                bars.append(t(X(END), y + BAR + 17, l + ' fits' if l else 'nothing fits in 10 seconds', 15, right + ' ' + bold + ' fill="%s"' % (DOT[l] if l else '#55555e')))
                edges = sorted((need[l], l) for l in LEVELS if need[l] < END)
                for at, (v, l) in zip(apart([X(v) for v, _ in edges]), edges):          # the exact seconds, side by side where the edges are close
                    bars.append(t(at, y + BAR + 17, '%.1f' % v, 15, mid + ' %s fill="%s"' % (bold, DOT[l])))
                for i, l in enumerate(LEVELS):
                    at, color = y + 15 + i * LANE, DOT[l]
                    said = [q for q, _ in runs[l] if q != NEVER]
                    low, high = min(said), max(said)
                    dots.append('<path d="M%.1f %dv22M%.1f %dH%.1f%s" stroke="%s" stroke-width="2.2" fill="none"/>' % (
                        X(low), at - 11, X(low), at, X(min(high, END)), 'M%.1f %dv22' % (X(high), at - 11) if high <= END else 'l-7 -5m7 5l-7 5', color))
                    dots.append(t(X(low) - 6, at + 5, '%.1f' % low, 14, right + HALO + ' fill="%s"' % color))
                    if high <= END:
                        dots.append(t(X(high) + 7, at + 5, '%.1f' % high, 14, HALO + ' fill="%s"' % color))
                    late, never = sum(END < q < NEVER for q, _ in runs[l]), sum(q == NEVER for q, _ in runs[l])
                    if late or never:
                        dots.append(t(X(END) + 8, at + 5, ', '.join((['+%d, up to %.0f s' % (late, high)] if late else []) + (['%d never' % never] if never else [])), 13, bold + ' fill="%s"' % color))
                    for q, ok in runs[l]:
                        if q <= END:
                            dots.append('<circle cx="%.1f" cy="%d" r="4" fill="%s" stroke="%s" stroke-width="%s"/>' % (X(q), at, *((color, '#ffffff', '.8') if ok else ('#ffffff', color, '1.8'))))
                    if need[l] < END:
                        dots.append('<circle cx="%.1f" cy="%d" r="7.5" fill="none" stroke="#16161a" stroke-width="2.4"/>' % (X(need[l]), at))
                # below the bar: all five levels together, and the same without max
                for n_line, (words_left, which) in enumerate((('all together, with max', LEVELS), ('all together, without max', LEVELS[:-1]))):
                    at, every = y + BAR + 44 + 36 * n_line, [r for r in rows if (r['model'], r['sentence']) == (m, s) and w in ('zero', r['way']) and r['level'] in which]
                    spoke = [r for r in every if not r['silent']]
                    bars.append('<rect x="%d" y="%d" width="%d" height="32" fill="#dcdce4"/>' % (LEFT, at - 16, END * S))
                    bars.append(t(184, at + 5, words_left, 12, right + ' %s fill="%s"' % (bold, WAYIN)))
                    if sec:
                        bars.append('<rect x="%.1f" y="%d" width="%.1f" height="32" fill="#dcdce4"/>' % (P(0), at - 16, P(70) - P(0)))
                        v, by = zip(*sorted((100 * r['request_after'] / first(r), r['level']) for r in spoke))
                        dots += cloud([P(q) for q in v], at, by) + [t(P(v[0]) - 5, at + 5, '%.0f%%' % v[0], 13, right + HALO + ' fill="%s"' % WAYIN), t(P(v[-1]) + 5, at + 5, '%.0f%%' % v[-1], 13, HALO + ' fill="%s"' % WAYIN),
                                                               t(LEFT - 14, at + 5, '%.0f %%' % median(v), 15, right + ' %s fill="%s"' % (bold, WAYIN))]
                        v, by = zip(*sorted((r['request_after'], r['level']) for r in every))
                        dots += cloud([X(q) for q in v], at, by) + [t(X(v[0]) - 5, at + 5, '%.1f' % v[0], 13, right + HALO + ' fill="%s"' % WAYIN), t(X(v[-1]) + 5, at + 5, '%.1f' % v[-1], 13, HALO + ' fill="%s"' % WAYIN)]
                    v, by = zip(*sorted((first(r) - (0 if sec else r['request_after']), r['level']) for r in spoke))
                    late, never = sum(q > END for q in v), len(every) - len(spoke)
                    mid_run = median([NEVER if r['silent'] else first(r) - (0 if sec else r['request_after']) for r in every])
                    dots += cloud([X(q) for q in v if q <= END], at, by, X(END) if late else None, X(mid_run)) + [t(X(v[0]) - 6, at + 5, '%.1f' % v[0], 14, right + HALO + ' fill="%s"' % WAYIN)]
                    fit = edge(sorted((NEVER if r['silent'] else first(r) - (0 if sec else r['request_after']), r['right'] is True) for r in every))
                    if fit < END:
                        dots.append('<circle cx="%.1f" cy="%d" r="8.5" fill="none" stroke="#16161a" stroke-width="2.6"/>' % (X(fit), at))
                    if not late:
                        dots.append(t(X(v[-1]) + 7, at + 5, '%.1f' % v[-1], 14, HALO + ' fill="%s"' % WAYIN))
                    words = ['4 of 5 never as expected' if fit == NEVER else '4 of 5 in time: %.1f s' % fit, 'middle run: %.1f s' % mid_run]
                    if late or never:
                        words[1] += ' · ' + ', '.join((['+%d, up to %.0f s' % (late, v[-1])] if late else []) + (['%d never' % never] if never else []))
                    dots += [t(X(END) + 8, at - 1, words[0], 14, bold + ' fill="#16161a"'), t(X(END) + 8, at + 14, words[1], 12, 'fill="%s"' % WAYIN)]
                y += ROW
            # the counterpart of the optimum: only the way in, without the model; sixth line: all levels together
            tall, all_, lanes = BAR + 40, y + 150, [(l, DOT[l], y + 15 + i * LANE) for i, l in enumerate(LEVELS)]
            bars += [t(180, y + tall / 2 + 2, 'Only the way in', 16, right + ' ' + bold), t(180, y + tall / 2 + 22, 'without the model', 13, right + ' fill="%s"' % WAYIN),
                     '<rect x="%d" y="%d" width="%d" height="%d" fill="#f0f0f3"/>' % (LEFT, y, END * S, tall), '<rect x="%d" y="%d" width="%d" height="38" fill="#dcdce4"/>' % (LEFT, y + BAR + 2, END * S)]
            for k, w in enumerate(BARS[1:]):
                every = [r for r in rows if (r['model'], r['sentence'], r['way']) == (m, s, w)]
                sec = median([r['request_after'] for r in every])
                bars += ['<path d="M%.1f %dv%d" stroke="%s" stroke-width="3" stroke-opacity=".45"/>' % (X(sec), y, tall, WAYIN), t(X(sec) + {'plugin': -28, 'key': 0, 'escape': 42}[w], y + tall + (31 if w == 'key' else 16), NAME[w], 13, mid + ' fill="%s"' % WAYIN)]
                for l, color, at in lanes + [('all together', WAYIN, all_)]:
                    v, by = zip(*sorted((r['request_after'], r['level']) for r in every if l in (r['level'], 'all together')))
                    dots += [bracket(X(v[0]), X(v[-1]), at, color, 10)] + ['<circle cx="%.1f" cy="%.1f" r="3.6" fill="%s" stroke="#ffffff" stroke-width=".8"/>' % (X(q), at + (0 if l in LEVELS else (-7, 0, 7)[n % 3]), DOT[by[n]]) for n, q in enumerate(v)]
                    dots.append(middle_mark(X(median(v)), at))
                    if k == 0:
                        bars.append(t(X(1.9), at + 5, l, 15, '%s fill="%s"' % (bold, color)))
                    bars.append(t(X(2.95) + (0, 225, 507)[k], at + 5, '%s: <tspan font-weight="700">%.2f</tspan> (%.2f to %.2f)' % (NAME[w], median(v), v[0], v[-1]), 13, 'fill="%s"' % color))
            y += tall + 38
        o += ['<path d="M%.1f %dV%d" stroke="#16161a" stroke-opacity=".28"/>' % (X(v), top - 4, y - 18) for v in range(END + 1)]
        o[-(END + 1):-(END + 1)] = bars
        o += dots
        y += 46
    key, x = [], 20
    for l in LEVELS:
        key += ['<rect x="%d" y="312" width="58" height="22" rx="3" fill="%s"/>' % (x, PALE[l]), '<circle cx="%d" cy="323" r="5" fill="%s"/>' % (x + 16, DOT[l]), '<path d="M%d 312v22" stroke="%s" stroke-width="3"/>' % (x + 30, DOT[l]), t(x + 68, 329, l, 17, bold + ' fill="%s"' % DOT[l])]
        x += 160
    key += ['<rect x="%d" y="312" width="30" height="22" rx="3" fill="#c3c3d0"/><path d="M%d 312v22" stroke="%s" stroke-width="3"/><circle cx="%d" cy="323" r="4" fill="%s"/>' % (x, x + 30, WAYIN, x + 14, WAYIN), t(x + 44, 329, 'the way in: until the words have reached the model', 17, bold + ' fill="%s"' % WAYIN)]
    key += ['<circle cx="27" cy="359" r="5" fill="#55555e"/>', t(42, 364, 'one run, on the line of its level'),
            '<circle cx="306" cy="359" r="6.5" fill="none" stroke="#16161a" stroke-width="2"/>', t(322, 364, '4 of 5 are in time: the bar changes its colour; below: the seconds'),
            '<circle cx="856" cy="359" r="4.5" fill="#ffffff" stroke="#55555e" stroke-width="1.8"/>', t(870, 364, 'answered, but not as we expected'),
            t(1160, 364, '+2', 14, bold), t(1186, 364, 'runs after 10 s'),
            '<path d="M20 386v12M20 392H78M78 386v12" stroke="#55555e" stroke-width="1.8"/>', t(90, 397, 'the bracket: from the quickest to the slowest run of this level, with the values at both ends'), middle_mark(860, 392), t(876, 397, 'the middle run')]
    notes = ['The bars of Plugin: hard, Steering: send now and Escape, then send: only the runs really made with this way in, 5 for each level, with the time we measured from the first key press to the first word.',
             'The way in: dark dots are single runs, the dark line is the median of all 25. The small chart on the left: seconds of the way in divided by the whole wait, for each run; the diamond is the middle run.',
             'So the more a model thinks, the less the way in counts. Runs that never answered have no share.',
             '“Only the way in”: over all runs the medians from low to max are 0.38, 0.39, 0.35, 0.33, 0.37 (Plugin: hard), 1.02, 1.06, 1.05, 1.02, 1.03 (Steering: send now) and 1.45, 1.46, 1.45, 1.46, 1.47 seconds (Escape, then send). We see no trend with the level.',
             'All together: here the colours show whether the level matters. For the first word they lie sorted, max far to the right. For the way in they lie mixed: the level makes no visible difference there.',
             '“With max”: the late fifth is mostly max, so these seconds depend on which levels we tested. “Without max”: only low to xhigh. If you know your level, take its own line.',
             'The optimum has 15 runs for each level and the others 5, so its brackets are wider by nature. One Sonnet run is missing (order, Steering: send now, low): it was finished before our message arrived.',
             'Part of the grey piece is our own waiting: our program pauses 0.8 seconds after Escape and 0.25 before Ctrl+X. Whoever builds it tighter may be quicker; we have not tried.',
             'A real bar can change its colour before the optimum does: it rests on 5 runs, the optimum on 15. That is chance. Differences of a few tenths can be chance too.',
             '“Optimal, zero cost”: an ideal way in that brings the words to the model in no time. It shows the model’s own time, without the way in, of all 15 runs of a level.',
             'A level fits when 4 of 5 runs had answered in time and as expected (12 of 15 at the optimum). That is our choice; with so few runs it is a guide and not a promise.',
             'The question begins with “Wait”: Haiku may have taken that as an order to wait, and there one run more or less turns the whole bar: don’t compare the three ways. One task, two sentences, one evening.']
    o += [t(20, y + 4 + 22 * i, n, 15, 'fill="#45454d"') for i, n in enumerate(notes)]
    head = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" font-family="system-ui, sans-serif" fill="#16161a">' % (W, y + 264), '<rect width="100%" height="100%" fill="#ffffff"/>',
            t(20, 40, 'How much thinking can I afford?', 28, bold), t(20, 74, 'An agent says “I am starting” and calculates in its head. Four seconds later somebody cuts in by voice. How many seconds until the agent says its first word?', 18)]
    for i, (name, words) in enumerate(MEANS):
        head += [t(20, 112 + 28 * i, name, 17, bold), t(222, 112 + 28 * i, words, 17)]
    head.append(t(20, 278, 'How to read it: find your seconds, go straight down. The colour of the bar is the highest thinking level that still fits.', 18, bold))
    open(out, 'w').write('\n'.join(head + key + o + ['</svg>']))


def cloud(xs, y, levels, arrow=None, middle=None):
    """Many runs on one line: dots in three heights, a bracket (or an arrow, if runs lie outside), a diamond on the middle run."""
    line = '<path d="M%.1f %dv20M%.1f %dH%.1f%s" stroke="%s" stroke-width="2" fill="none"/>' % (
        xs[0], y - 10, xs[0], y, arrow or xs[-1], 'l-7 -5m7 5l-7 5' if arrow else 'M%.1f %dv20' % (xs[-1], y - 10), WAYIN)
    return [line] + ['<circle cx="%.1f" cy="%d" r="3.4" fill="%s" stroke="#ffffff" stroke-width=".8"/>' % (x, y + (-6, 0, 6)[n % 3], DOT[levels[n]]) for n, x in enumerate(xs)] + [
        middle_mark(median(xs) if middle is None else middle, y)]


def middle_mark(x, y):
    return '<path d="M%.1f %.1fl8 8l-8 8l-8 -8z" fill="none" stroke="#16161a" stroke-width="2"/>' % (x, y - 8)


def bracket(a, b, y, color, h=13):
    return '<path d="M%.1f %.1fv%dM%.1f %.1fH%.1fM%.1f %.1fv%d" stroke="%s" stroke-width="2"/>' % (a, y - h, 2 * h, a, y, b, b, y - h, 2 * h, color)


def how(src, out, m='opus', s='how far', w='plugin'):
    """One bar, step by step: every run as a dot, the fourth of five ringed, and the bar below it."""
    rows = [r for r in map(json.loads, open(src)) if 'right' in r and r.get('request_after') is not None and (r['silent'] or first(r) >= r['request_after'])]
    W, LEFT, S, END, ROW, TOP = 1750, 410, 112, 10, 58, 252
    t = lambda x, y, q, size=15, more='': '<text x="%.1f" y="%.1f" font-size="%d" %s>%s</text>' % (x, y, size, more, q)
    bold, mid, right = 'font-weight="700"', 'text-anchor="middle"', 'text-anchor="end"'
    X = lambda v: LEFT + v * S
    base, sec = TOP + 6 * ROW + 14, share(rows, w, model=m, sentence=s)[0]
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" font-family="system-ui, sans-serif" fill="#16161a">' % (W, base + 116), '<rect width="100%" height="100%" fill="#ffffff"/>',
         t(20, 40, 'How one bar is made', 28, bold),
         t(20, 74, 'The example: %s is asked “%s”, and the words get in by %s. Every dot is one run that we measured.' % (NAME[m], SAID[s].split('“')[1].rstrip('”'), NAME[w]), 18),
         t(20, 106, '1.', 17, bold), t(46, 106, 'Grey: how long the way in took. 25 runs, %.1f seconds in the middle.' % sec, 17),
         t(20, 132, '2.', 17, bold), t(46, 132, 'Colour: when the first word came. 5 runs for each thinking level.', 17),
         t(20, 158, '3.', 17, bold), t(46, 158, 'The ring is the 4th of 5. From these seconds on, the level fits: 4 of 5 runs were in time. There the bar gets the colour of this level.', 17),
         t(20, 184, '4.', 17, bold), t(46, 184, 'The bracket goes from the quickest to the slowest run.', 17)]
    for v in range(END + 1):
        o += ['<path d="M%.1f %dV%d" stroke="#d9d9e0"/>' % (X(v), TOP - 8, base + 56), t(X(v), TOP - 16, '%d s' % v, 15, mid + ' ' + bold)]
    y = TOP + ROW / 2
    took = sorted(r['request_after'] for r in rows if (r['model'], r['sentence'], r['way']) == (m, s, w))
    o += [t(LEFT - 14, y + 6, 'way in', 17, right + ' %s fill="%s"' % (bold, WAYIN)), t(X(sec), y - 17, '%.1f' % sec, 17, mid + ' %s fill="%s"' % (bold, WAYIN)), bracket(X(took[0]), X(took[-1]), y, WAYIN),
          t(X(took[0]) - 3, y + 24, '%.1f' % took[0], 14, right + ' fill="%s"' % WAYIN), t(X(took[-1]) + 6, y + 5, '%.1f' % took[-1], 14, 'fill="%s"' % WAYIN),
          '<path d="M%.1f %.1fV%d" stroke="%s" stroke-width="2" stroke-dasharray="4 4"/>' % (X(sec), y, base, WAYIN)]
    o += ['<circle cx="%.1f" cy="%.1f" r="4" fill="%s" stroke="#ffffff"/>' % (X(v), y + (-9, 0, 9)[k % 3], WAYIN) for k, v in enumerate(took)]
    steps, best, need = [(0, None)], -1, {}
    for i, l in enumerate(LEVELS):
        y, runs = TOP + (i + 1) * ROW + ROW / 2, dots_of(rows, m, l, s, w)
        e = need[l] = edge(runs)
        o += [t(LEFT - 14, y + 6, l, 17, right + ' %s fill="%s"' % (bold, DOT[l])), '<path d="M%.1f %.1fV%d" stroke="%s" stroke-width="2" stroke-dasharray="4 4"/>' % (X(e), y, base, DOT[l])]
        a, b = runs[0][0], runs[-1][0]
        o += [bracket(X(a), X(b), y, DOT[l]), t(X(a) - 10, y + 5, '%.1f' % a, 14, right + ' fill="%s"' % DOT[l]), t(X(b) + 10, y + 5, '%.1f' % b, 14, 'fill="%s"' % DOT[l])]
        o += ['<circle cx="%.1f" cy="%.1f" r="6" fill="%s" stroke="#ffffff"/>' % (X(min(q, END)), y, DOT[l]) for q, _ in runs]
        o += ['<circle cx="%.1f" cy="%.1f" r="10" fill="none" stroke="#16161a" stroke-width="3"/>' % (X(e), y), t(X(e), y - 16, '%.1f' % e, 17, mid + ' %s fill="%s"' % (bold, DOT[l]))]
    for v, i in sorted((need[l], i) for i, l in enumerate(LEVELS)):
        if i > best and v < END:
            best = i
            steps.append((v, LEVELS[i]))
    for (a, l), (b, _) in zip(steps, steps[1:] + [(END, None)]):
        o.append('<rect x="%.1f" y="%d" width="%.1f" height="40" fill="%s"/>' % (X(a), base, (b - a) * S, PALE[l]))
        if l:
            o.append('<path d="M%.1f %dv40" stroke="%s" stroke-width="3"/>' % (X(a), base, DOT[l]))
        if l and (b - a) * S > 60:
            o.append(t(X((a + b) / 2), base + 26, l, 16, mid + ' %s fill="%s"' % (bold, DOT[l])))
    o += ['<rect x="%d" y="%d" width="%.1f" height="40" fill="#c3c3d0"/><path d="M%.1f %dv40" stroke="%s" stroke-width="3"/>' % (LEFT, base, sec * S, X(sec), base, WAYIN),
          t(X((sec + steps[1][0]) / 2), base + 26, 'nothing fits', 16, mid + ' %s fill="#55555e"' % bold), t(LEFT - 14, base + 26, 'the bar', 18, right + ' ' + bold)]
    edges = sorted([(sec, WAYIN)] + [(need[l], DOT[l]) for l in LEVELS])
    for at, (v, c) in zip(apart([X(v) for v, _ in edges]), edges):
        o.append(t(at, base + 58, '%.1f' % v, 15, mid + ' %s fill="%s"' % (bold, c)))
    lower = [l for i, l in enumerate(LEVELS) if any(need[k] <= need[l] for k in LEVELS[i + 1:])]
    note = 'The colour is always the highest level that fits. %s' % ('%s has no piece of its own here, because a higher level fitted just as early. ' % ' and '.join(lower).capitalize() if lower else '')
    o += [t(20, base + 88, note + '4 of 5 is our choice; with so few runs it is a guide and not a promise.', 15, 'fill="#45454d"'), '</svg>']
    open(out, 'w').write('\n'.join(o))


def table(src, out):
    """Every dot of the picture with its file, so that anybody can check it."""
    rows = [r for r in map(json.loads, open(src)) if 'right' in r]
    o = ['# Every dot in the time budget', '', 'Each line is one dot of [time-budget.svg](time-budget.svg). “First word” is what we measured, and the dot in the bar of this way in. '
         '“Own time” is without the way in, and the dot in the bar “Optimal, zero cost”. **Bold** = the run that makes 4 of 5: there the bar changes its colour. '
         'Made by `kit/budget_map.py --table`.', '']
    for s in SENTENCES:
        for m in MODELS:
            o += ['## %s, %s' % (NAME[m], SAID[s]), '', '| Level | Way in | Run | First word | Own time | As expected |', '|---|---|---|---|---|---|']
            for l in LEVELS:
                for w in BARS[1:]:
                    g = sorted((r for r in rows if (r['model'], r['level'], r['sentence'], r['way']) == (m, l, s, w)), key=lambda r: NEVER if r['silent'] else first(r))
                    used = [r for r in g if r.get('request_after') is not None and (r['silent'] or first(r) >= r['request_after'])]
                    e = edge(dots_of(used, m, l, s, w))
                    for r in g:
                        f = '-'.join((m, l, w, s.replace(' ', '_'), str(r['block']))) + ('-attempt%d' % r['attempt'] if r['attempt'] > 1 else '')
                        b = '**' if r in used and not r['silent'] and first(r) == e and r['right'] else ''
                        o.append('| %s | %s | [watch](svg/main/%s.svg) · [log](../recordings/main/%s.session.jsonl) | %s | %s | %s |' % (
                            l, NAME[w], f, f, 'none' if r['silent'] else '%s%.2f s%s' % (b, first(r), b), 'none' if r['silent'] else '–' if r not in used else '%.2f s' % (first(r) - r['request_after']),
                            'answered before our message arrived, not used' if r not in used else 'no answer' if r['silent'] else 'yes' if r['right'] else 'no'))
            o.append('')
    open(out, 'w').write('\n'.join(o))


def contribution(src, out=None):
    """The part of the way in, by thinking level: a table."""
    rows = [r for r in map(json.loads, open(src)) if 'right' in r and r.get('request_after') is not None and (r['silent'] or first(r) >= r['request_after'])]
    print('| Way in | Said | Seconds | %s |\n|---|---|---|%s' % (' | '.join(LEVELS), '---|' * 5))
    for w in BARS[1:]:
        for s in SENTENCES:
            print('| %s | %s | %.2f s | %s |' % (NAME[w], SAID[s], share(rows, w, sentence=s)[0], ' | '.join('%.0f %%' % share(rows, w, sentence=s, level=l)[1] for l in LEVELS)))
    print('\nDoes the thinking level change the way in? Median seconds of the way in by level, rank correlation with the level, and how often shuffled levels give one as strong:\n')
    print('| Way in | %s | Rank correlation | p (not corrected) |\n|---|%s---|---|' % (' | '.join(LEVELS), '---|' * 5))
    for w in BARS[1:]:
        g, rng = [r for r in rows if r['way'] == w], random.Random(1)
        x, y = ranks([LEVELS.index(r['level']) for r in g]), ranks([r['request_after'] for r in g])
        here, hits = correlation(x, y), 0
        for _ in range(10000):
            rng.shuffle(x)
            hits += abs(correlation(x, y)) >= abs(here) - 1e-12
        print('| %s | %s | %+.2f | %.2f |' % (NAME[w], ' | '.join('%.2f' % median([r['request_after'] for r in g if r['level'] == l]) for l in LEVELS), here, (hits + 1) / 10001))


if __name__ == '__main__':
    (contribution if '--contribution' in sys.argv else how if '--how' in sys.argv else table if '--table' in sys.argv else main)(*[a for a in sys.argv[1:] if a[:2] != '--'])
