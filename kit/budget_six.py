"""How much thinking can I afford? For all six ways in, cut in at half of the task.   python3 budget_six.py bars.json ../gallery/budget-six.svg [invented]

Find your seconds, go straight down: the colour is the highest thinking level at which four of five runs have begun to answer in time.
Calculated by the formula of bars.py (the three tasks mixed), not counted from runs.
"""
import json, math, sys

LEVELS = ('low', 'medium', 'high', 'xhigh', 'max')
WAYS = (('plugin', 'Plugin: hard'), ('key', 'Steering: send now'), ('escape', 'Escape, then send'), ('enter', 'Steering'), ('plugin-gentle', 'Plugin: gentle'), ('monitor', 'Monitor'))
LINE = {'low': '#1c8a4b', 'medium': '#1479b8', 'high': '#7a3fc4', 'xhigh': '#c96a00', 'max': '#c01f36'}
PALE = {None: '#f0f0f3', 'low': '#cdeeda', 'medium': '#cbe6f8', 'high': '#e4d6f7', 'xhigh': '#ffe2bd', 'max': '#fbd0d5'}
TICKS = (0, 2, 4, 6, 8, 10, 20, 40, 60)


def main(source, out, made_up=None):
    told = json.load(open(source))
    t = lambda x, y, s, size=16, more='': '<text x="%.1f" y="%.1f" font-size="%d" %s>%s</text>' % (x, y, size, more, s)
    B, MID, END, SOFT = 'font-weight="700"', 'text-anchor="middle"', 'text-anchor="end"', 'fill="#45454d"'
    X = lambda v: 220 + (78 * v if v <= 10 else 794 + 7.1 * (min(v, 60) - 10))      # the first ten seconds wide, the rest squeezed
    o = [t(20, 42, 'How much thinking can I afford?', 28, B), t(20, 74, 'You cut in halfway through a task. Find the seconds you can wait and go straight down: the colour is the highest thinking level that still fits.', 17)]
    if made_up:
        o += ['<rect x="1090" y="14" width="290" height="40" rx="8" fill="#c2410c"/>', t(1235, 41, 'INVENTED NUMBERS', 21, MID + ' fill="#fff" ' + B)]
    x = 20
    for l in LEVELS:
        o += ['<rect x="%d" y="92" width="34" height="18" rx="3" fill="%s"/><path d="M%d 92v18" stroke="%s" stroke-width="3"/>' % (x, PALE[l], x + 17, LINE[l]), t(x + 42, 107, l, 17, B + ' fill="%s"' % LINE[l])]
        x += 130
    o.append(t(x + 10, 107, 'Line: from here on, four of five runs have begun to answer.', 16))
    y = 150
    o += [t(X(5), y - 8, 'seconds until the first word', 15, MID + ' ' + SOFT), t(X(60), y - 8, 'too long to wait, squeezed', 16, END + ' fill="#c2410c" font-weight="700"')]
    o += [t(X(v), y + 14, '%d s' % v, 15, MID + ' ' + B) for v in TICKS]
    y += 24
    for m in ('opus', 'sonnet', 'haiku'):
        o.append(t(20, y + 22, m.capitalize(), 20, B))
        if m == 'haiku':
            o.append(t(100, y + 21, 'Rough: Haiku’s times jump about. Don’t plan with these seconds.', 16, B + ' fill="#c2410c"'))
        y += 32
        for i, (w, name) in enumerate(WAYS):
            need = {l: told['%s %s %s' % (m, l, w)]['in_time'] for l in LEVELS}
            o += [t(206, y + 21, name, 16, END), '<rect x="%.1f" y="%d" width="%.1f" height="30" fill="%s"/>' % (X(0), y, X(60) - X(0), PALE[None])]
            for a, b in zip(*(lambda e: (e, e[1:] + [60]))(sorted(need.values()))):
                best = [l for l in LEVELS if need[l] <= a][-1]
                o.append('<rect x="%.1f" y="%d" width="%.1f" height="30" fill="%s"/>' % (X(a), y, max(X(min(b, 60)) - X(a), 0), PALE[best]))
            for l, v in need.items():
                if v <= 60 and not any(need[h] <= v for h in LEVELS[LEVELS.index(l) + 1:]):      # a higher level that is as quick makes the lower line useless
                    o.append('<path d="M%.1f %dv30" stroke="%s" stroke-width="3"/>' % (X(v), y, LINE[l]))
            o.append('<rect x="%.1f" y="%d" width="12.5" height="30" fill="#fff"/>' % (X(10) + 1, y))
            late = [l for l in LEVELS if 60 < need[l]]
            if late:
                o.append(t(X(60) - 6, y + 20, ', '.join('%s: %.0f s' % (l, need[l]) for l in late), 14, END + ' ' + B))
            y += 34
            if i == 2:
                y += 10
        y += 12
    o += ['<path d="M%.1f 170V%d" stroke="#16161a" stroke-opacity=".13"/>' % (X(v), y - 12) for v in TICKS] + ['<path d="M%.1f 170V%d" stroke="#16161a" stroke-width="2" stroke-dasharray="6 4"/>' % (X(10) + 7, y - 12)]
    fits = [l for l in LEVELS if told['opus %s key' % l]['in_time'] <= 4]
    soft = [l for l in LEVELS if told['opus %s enter' % l]['in_time'] <= 4]
    o += [t(20, y + 12, 'How to read it: you can wait four seconds, with Opus. Steering: send now: %s. Steering: %s.' % ('up to ' + fits[-1] if fits else 'no level fits', 'up to ' + soft[-1] if soft else 'no level fits'), 17, B),
          t(20, y + 38, 'Above: the three ways that stop the agent. Below, after the small gap: the three that let it finish.', 15, SOFT),
          t(20, y + 60, 'Calculated by the formula, not counted; Opus and Sonnet: each line may lie 15 to 40 % off. At max, stopped runs took longer in the first tests.', 15, SOFT)]
    open(out, 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 %d" font-family="system-ui, sans-serif" fill="#16161a"><rect width="100%%" height="100%%" fill="#fff"/>%s</svg>' % (y + 80, '\n'.join(o)))


if __name__ == '__main__':
    main(*sys.argv[1:4])
