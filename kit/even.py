"""Every run on an even scale, with one middle value for each way in, so that a small difference looks small.

  python3 even.py ../results/main.jsonl ../gallery/even-seconds.svg                        from the first key
  python3 even.py ../results/main.jsonl ../gallery/even-seconds-adjusted.svg --adjusted    from the new request

Description only. Asked for after the results were seen.
"""
import json, sys
from analysis import LEVELS, MODELS, NEVER, WAYS, first, median

NAME = {'opus': 'Opus 5.6', 'sonnet': 'Sonnet 5.6', 'haiku': 'Haiku 5.5'}
SAID = {'how far': '“Wait, how far are you?”', 'leave': '“Leave that”'}
WAY = {'key': ('#2a78d6', 'Steering: send now'), 'escape': ('#b45309', 'Escape, then send'), 'plugin': ('#0f8a5f', 'Plugin: hard')}
LEFT, PLOT, GAP, LINE, ROW, TOP, END = 170, 400, 150, 17, 80, 130, 10
W = LEFT + 2 * PLOT + 2 * GAP - 10
INK, GREY = '#1b1b1f', '#55555e'


def main(src, out, adjusted):
    rows = [r for r in map(json.loads, open(src)) if 'right' in r]
    if adjusted:                                         # one run answered before our message arrived: it has no such time
        rows = [r for r in rows if r.get('request_after') is not None and (r['silent'] or first(r) >= r['request_after'])]
    sec = (lambda r: first(r) - r['request_after']) if adjusted else first
    X = lambda v, p: LEFT + p * (PLOT + GAP) + PLOT * min(v, END) / END
    t = lambda x, y, s, size=15, more='': '<text x="%.1f" y="%.1f" font-size="%d" %s>%s</text>' % (x, y, size, more, s)
    h = TOP + 3 * (5 * ROW + 36) + 70
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="system-ui, sans-serif" fill="%s">' % (W, h, W, h, INK),
         '<rect width="100%" height="100%" fill="#ffffff"/>',
         t(20, 34, 'Seconds the model itself needs until its first word (our typing taken out)' if adjusted else 'Seconds until the first word after an interruption', 20, 'font-weight="700"')]
    x = 20
    for c, name in WAY.values():
        o += ['<rect x="%d" y="54" width="7" height="15" fill="%s"/>' % (x, c), t(x + 14, 67, name, 15, 'font-weight="700" fill="%s"' % c)]
        x += 100
    o += ['<rect x="%d" y="54" width="7" height="15" fill="%s"/>' % (x, INK), t(x + 14, 67, 'All three together', 15, 'font-weight="700"')]
    x += 170
    o.append(t(x + 10, 67, 'thick mark and number: middle value (median) · pale dot: one run', 15, 'fill="%s"' % GREY))
    for p, s in enumerate(SAID):
        o.append(t(X(0, p), 106, SAID[s], 17, 'font-weight="700"'))
    y = TOP
    for m in MODELS:
        o.append(t(20, y + 45, NAME[m], 16, 'font-weight="700"'))
        for p in (0, 1):
            for v in range(END + 1):
                o.append('<path d="M%.1f %.1fv%d" stroke="%s"/>' % (X(v, p), y, 5 * ROW, '#77777f' if v % 5 == 0 else '#c6c6cf'))
        for i, l in enumerate(LEVELS):
            if i:
                o.append('<path d="M%d %.1fH%d" stroke="#e8e8ed"/>' % (LEFT - 60, y, W - 20))
            o.append(t(LEFT - 14, y + 45, l, 15, 'text-anchor="end" fill="%s"' % GREY))
            for p, s in enumerate(SAID):
                every = median([sec(r) for r in rows if (r['model'], r['level'], r['sentence']) == (m, l, s)])
                low = y + 14 + 3 * LINE
                if every <= END:
                    o += ['<path d="M%.1f %.1fV%.1f" stroke="%s" stroke-width="1.5"/>' % (X(every, p), y + 5, low, INK),
                          '<rect x="%.1f" y="%.1f" width="6" height="15" fill="%s"/>' % (X(every, p) - 3, low - 7.5, INK)]
                o.append(t(X(END, p) + 12, low + 5, 'none' if every == NEVER else '%.1f s' % every, 14, 'font-weight="700"'))
                for k, w in enumerate(WAYS):
                    v, c, at = sorted(sec(r) for r in rows if (r['model'], r['level'], r['sentence'], r['way']) == (m, l, s, w)), WAY[w][0], y + 14 + k * LINE
                    if not v:
                        continue
                    mid, late = median(v), sum(q > END for q in v)
                    o += ['<circle cx="%.1f" cy="%.1f" r="3.4" fill="%s" fill-opacity=".35"/>' % (X(q, p), at, c) for q in v if q <= END]
                    if mid <= END:
                        o.append('<rect x="%.1f" y="%.1f" width="6" height="15" fill="%s"/>' % (X(mid, p) - 3, at - 7.5, c))
                    o.append(t(X(END, p) + 12, at + 5, 'none' if mid == NEVER else '%.1f s' % mid, 14, 'font-weight="700" fill="%s"' % c))
                    if late:
                        o.append(t(X(END, p) + 70, at + 5, '%d slower' % late, 12, 'fill="%s"' % GREY))
            y += ROW
        for p in (0, 1):
            for v in range(END + 1):
                o.append(t(X(v, p), y + 17, '%d s' % v, 14, 'text-anchor="middle" font-weight="600" fill="%s"' % INK))
        y += 36
    n = {len([r for r in rows if (r['model'], r['level'], r['sentence'], r['way']) == q]) for q in ((m, l, s, w) for m in MODELS for l in LEVELS for s in SAID for w in WAYS)}
    o.append(t(20, y + 22, 'Every second is equally wide. “slower” = runs beyond 10 seconds or without an answer; they count in the middle value.', 13, 'fill="%s"' % GREY))
    o.append(t(20, y + 42, 'Each coloured middle value comes from %s runs only, the black one from up to 15. That is a hint and no proof; the ways are compared over all 150 pairs in the table.' % ' or '.join(map(str, sorted(n))), 13, 'fill="%s"' % GREY))
    open(out, 'w').write('\n'.join(o + ['</svg>']))


if __name__ == '__main__':
    main(*sys.argv[1:3], adjusted='--adjusted' in sys.argv)
