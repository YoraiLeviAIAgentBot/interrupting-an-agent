"""All 90 combinations of model, thinking level and way in: what does an interruption cost?   python3 six_ways.py bars.json ../gallery/six-ways.svg

Each field has two bars: blue, seconds until the first word; red, seconds by which the work is finished later (pale: may just as well be zero). Numbers from bars.py.
"""
import json, sys

WAYS = (('plugin', 'Plugin: hard'), ('key', 'Steering: send now'), ('escape', 'Escape, then send'), ('enter', 'Steering'), ('plugin-gentle', 'Plugin: gentle'), ('monitor', 'Monitor'))
LEVELS, BLUE, RED, PALE, TOP = ('low', 'medium', 'high', 'xhigh', 'max'), '#1f5fbf', '#c2410c', '#f0b79f', 40


def main(source, out, made_up=None):
    told = json.load(open(source))
    t = lambda x, y, s, size=16, more='': '<text x="%.1f" y="%.1f" font-size="%d" %s>%s</text>' % (x, y, size, more, s)
    B, MID, END, SOFT = 'font-weight="700"', 'text-anchor="middle"', 'text-anchor="end"', 'fill="#45454d"'
    X, S = lambda w: 150 + w * 207 + (12 if w > 2 else 0), 145 / TOP
    o = [t(20, 40, 'All six ways in, at every model and level', 28, B), '<rect x="20" y="58" width="26" height="13" rx="3" fill="%s"/>' % BLUE, t(54, 70, 'you wait: seconds until the first word', 17),
         '<rect x="400" y="58" width="26" height="13" rx="3" fill="%s"/>' % RED, t(434, 70, 'the work is finished later, seconds', 17), '<rect x="760" y="58" width="26" height="13" rx="3" fill="%s"/>' % PALE, t(794, 70, 'may just as well be zero', 17),
         t(X(0), 106, 'THEY STOP IT', 16, B + ' ' + SOFT), t(X(3), 106, 'THEY LET IT FINISH', 16, B + ' ' + SOFT)]
    if made_up:
        o += ['<rect x="1090" y="14" width="290" height="40" rx="8" fill="%s"/>' % RED, t(1235, 41, 'INVENTED NUMBERS', 21, MID + ' fill="#fff" ' + B)]
    o += [t(X(i), 130, n, 17, B) for i, (_, n) in enumerate(WAYS)]
    y = 146
    for m in ('opus', 'sonnet', 'haiku'):
        o += ['<path d="M20 %dH1380" stroke="#16161a" stroke-width="2"/>' % y, t(20, y + 24, m.capitalize(), 20, B)] + ([t(100, y + 23, 'Rough: Haiku’s times jump about. Don’t plan with these seconds.', 16, B + ' fill="%s"' % RED)] if m == 'haiku' else [])
        y += 34
        for l in LEVELS:
            o += ['<rect x="20" y="%d" width="1360" height="40" fill="#f6f6f8"/>' % y, t(136, y + 26, l, 17, END + ' ' + B)]
            for i, (w, _) in enumerate(WAYS):
                v = told['%s %s %s' % (m, l, w)]
                wait, late, sure = v['wait'][0], v['later'][0], v['later'][1] > 0
                for k, (n, c) in enumerate(((wait, BLUE), (late, RED if sure else PALE))):
                    size = min(max(n, 0), TOP) * S
                    o += ['<rect x="%.1f" y="%d" width="%.1f" height="14" rx="3" fill="%s"/>' % (X(i), y + 4 + 17 * k, size, c), t(X(i) + size + 6, y + 16 + 17 * k, ('%.1f' % n if n < 10 else '%.0f' % n) + (' *' if k and m == 'sonnet' and l in ('xhigh', 'max') else '') if k == 0 or sure else 'about 0' if n < 1 else '%.0f?' % n, 14, (B if k == 0 or sure else SOFT))]
                    if n > TOP:
                        o.append('<path d="M%.1f %dl6 -17h5l-6 17z" fill="#f6f6f8"/>' % (X(i) + size - 24, y + 20 + 17 * k))
            y += 44
        y += 10
    h = told['opus medium key']
    o += [t(20, y + 14, 'How to read it: Opus at medium, Steering: send now. You wait %.1f seconds, and the work is finished %s.' % (h['wait'][0], 'about %.0f seconds later' % h['later'][0] if h['later'][1] > 0 else 'not clearly later'), 17, B),
          t(20, y + 38, 'You cut in at half of the task. Each field: about four runs of its own; the formula lets the others help. Differences under a third may be chance.', 15, SOFT),
          t(20, y + 66, '* Probably 3 to 10 seconds too long. At these two levels Sonnet also took longer than our “usual time” when nobody stopped it.', 17, B)]
    open(out, 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 %d" font-family="system-ui, sans-serif" fill="#16161a"><rect width="100%%" height="100%%" fill="#fff"/>%s</svg>' % (y + 86, '\n'.join(o)))


if __name__ == '__main__':
    main(*sys.argv[1:4])
