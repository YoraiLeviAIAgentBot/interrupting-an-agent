"""One picture with every single run as a dot.

  python3 figure.py ../results/main.jsonl ../gallery/all-runs.svg
  python3 figure.py ../results/main.jsonl ../gallery/all-runs-adjusted.svg --adjusted

--adjusted: the clock starts when the model is asked anew, so our typing is not in it. Asked for after the results were seen.
"""
import json, math, sys
from analysis import LEVELS, MODELS, NEVER, first, median

NAME = {'opus': 'Opus 5.6', 'sonnet': 'Sonnet 5.6', 'haiku': 'Haiku 5.5'}
SAID = {'how far': '“Wait, how far are you?”', 'leave': '“Leave that”'}
WAY = {'key': ('#2a78d6', 'Steering: send now'), 'escape': ('#b45309', 'Escape, then send'), 'plugin': ('#0f8a5f', 'Plugin: hard')}
W, LEFT, PANEL, GAP, ROW, TOP = 1180, 190, 460, 40, 34, 120
LOW, HIGH = .7, 75


def x_of(t, p):
    x0 = LEFT + p * (PANEL + GAP)
    if t == NEVER:
        return x0 + PANEL - 12
    return x0 + (PANEL - 50) * (math.log(min(max(t, LOW), HIGH)) - math.log(LOW)) / (math.log(HIGH) - math.log(LOW))


def mark(way, x, y, c, wrong):
    if wrong:
        return '<path d="M%.1f %.1fl8 8m0 -8l-8 8" stroke="#c0262d" stroke-width="2.4" fill="none"/>' % (x - 4, y - 4)
    if way == 'escape':
        return '<path d="M%.1f %.1fl4.6 8h-9.2z" fill="%s" fill-opacity=".8"/>' % (x, y - 5, c)
    if way == 'plugin':
        return '<rect x="%.1f" y="%.1f" width="7.6" height="7.6" fill="%s" fill-opacity=".8"/>' % (x - 3.8, y - 3.8, c)
    return '<circle cx="%.1f" cy="%.1f" r="4.2" fill="%s" fill-opacity=".8"/>' % (x, y, c)


def main(src, out, adjusted=False):
    rows = [r for r in map(json.loads, open(src)) if 'right' in r]
    if adjusted:                                         # one run answered before our message arrived: it has no such time
        rows = [r for r in rows if r.get('request_after') is not None and (r['silent'] or first(r) >= r['request_after'])]
    first_ = (lambda r: first(r) - r['request_after']) if adjusted else first
    h = TOP + 3 * (5 * ROW + 26) + 50
    t = lambda x, y, s, size=15, more='': '<text x="%.1f" y="%.1f" font-size="%d" %s>%s</text>' % (x, y, size, more, s)
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" font-family="system-ui, sans-serif" fill="#1b1b1f">' % (W, h),
         '<rect width="100%" height="100%" fill="#ffffff"/>',
         t(20, 34, 'Seconds the model itself needs until its first word. Our typing is taken out. Every mark is one run.' if adjusted else 'Seconds until the first word after an interruption. Every mark is one run.', 20, 'font-weight="700"')]
    x = 20
    for w, (c, name) in WAY.items():
        o += [mark(w, x + 6, 60, c, False), t(x + 18, 65, name)]
        x += 100
    o += [mark('key', x + 6, 60, '', True), t(x + 18, 65, 'not what our rule expects'), '<path d="M%d 52v16" stroke="#1b1b1f" stroke-width="3"/>' % (x + 216), t(x + 226, 65, 'middle value')]
    y = TOP
    for p, s in enumerate(SAID):
        o.append(t(LEFT + p * (PANEL + GAP), 98, SAID[s], 17, 'font-weight="700"'))
    for m in MODELS:
        o.append(t(20, y + ROW * .62, NAME[m], 16, 'font-weight="700"'))
        for p in (0, 1):
            for v in (1, 2, 5, 10, 20, 50):
                o.append('<path d="M%.1f %.1fV%.1f" stroke="#e2e2e8"/>' % (x_of(v, p), y, y + 5 * ROW))
            o.append('<path d="M%.1f %.1fV%.1f" stroke="#c9c9d1" stroke-dasharray="3 4"/>' % (x_of(NEVER, p) - 18, y, y + 5 * ROW))
        for l in LEVELS:
            o.append(t(LEFT - 14, y + ROW * .62, l, 15, 'text-anchor="end" fill="#55555e"'))
            for p, s in enumerate(SAID):
                g = [r for r in rows if (r['model'], r['level'], r['sentence']) == (m, l, s)]
                for w in WAY:
                    for r in (r for r in g if r['way'] == w):
                        dy = {'key': -8, 'escape': 0, 'plugin': 8}[w]
                        o.append(mark(w, x_of(first_(r), p), y + ROW / 2 + dy, WAY[w][0], r['right'] is False))
                none = sum(first_(r) == NEVER for r in g)
                if none:
                    o.append(t(x_of(NEVER, p) + 9, y + ROW * .64, '×%d' % none, 12))
                if g:
                    mx = x_of(median([first_(r) for r in g]), p)
                    o.append('<path d="M%.1f %.1fv%d" stroke="#1b1b1f" stroke-width="3"/>' % (mx, y + 4, ROW - 8))
            y += ROW
        y += 26
    for p in (0, 1):
        for v in (1, 2, 5, 10, 20, 50):
            o.append(t(x_of(v, p), y - 6, '%d s' % v, 13, 'text-anchor="middle" fill="#55555e"'))
        o.append(t(x_of(NEVER, p), y - 6, 'none', 13, 'text-anchor="middle" fill="#55555e"'))
    o.append(t(20, y + 24, 'The scale is stretched on the left: each step to the right is a multiple. “none” = no word within 75 seconds.', 13, 'fill="#55555e"'))
    open(out, 'w').write('\n'.join(o + ['</svg>']))


if __name__ == '__main__':
    main(*sys.argv[1:3], adjusted='--adjusted' in sys.argv)
