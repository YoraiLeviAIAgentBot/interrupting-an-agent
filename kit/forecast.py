"""The test of the formula as a picture: 20 forecasts, written down first, and what the real runs then took.

  python3 forecast.py ../results/forecasts.json ../results/confirm.jsonl ../gallery/forecast.svg
"""
import json, math, sys

WAY = dict(plugin='Plugin: hard', key='Steering: send now', escape='Escape, then send', enter='Steering', monitor='Monitor') | {'plugin-gentle': 'Plugin: gentle'}
TASK, SHARE = dict(multiply='multiplication', walk='walk', route='route'), {'0.125': '1/8', '0.25': '1/4', '0.5': '1/2', '0.75': '3/4'}
B, MID, END, SOFT = 'font-weight="700"', 'text-anchor="middle"', 'text-anchor="end"', 'fill="#45454d"'
t = lambda x, y, s, size=16, more='': '<text x="%.1f" y="%.1f" font-size="%d" %s>%s</text>' % (x, y, size, more, s)


def main(told, confirm, out):
    told, seen = json.load(open(told)), {}
    for r in map(json.loads, open(confirm)):
        if r.get('used', True) and r.get('first'):
            seen.setdefault(' '.join(str(r[k]) for k in ('model', 'level', 'way', 'share', 'text', 'question', 'task')), []).append(r['first'])
    X = lambda v: 560 + math.log(max(v, 1)) / math.log(120) * 790
    o = [t(20, 42, 'We said the wait beforehand. Then we measured it.', 29, B),
         t(20, 74, '20 combinations that had never run. The forecasts were saved first, then each ran twice.', 17),
         '<rect x="20" y="92" width="44" height="16" rx="8" fill="#c9daf3"/><path d="M42 90v20" stroke="#1f5fbf" stroke-width="4"/>', t(74, 106, 'our forecast, and how far off we thought we might be'),
         '<circle cx="545" cy="100" r="6.5" fill="#16161a"/>', t(559, 106, 'a real run inside'), '<circle cx="725" cy="100" r="6.5" fill="#c2410c"/>', t(739, 106, 'a real run outside')]
    y = 150
    for v in (1, 2, 5, 10, 20, 50, 100):
        o += ['<path d="M%.1f %dV%d" stroke="#dcdce2"/>' % (X(v), y, y + 20 * 30 + 6), t(X(v), y - 8, '%d s' % v, 15, MID + ' ' + B)]
    for k in sorted(told, key=lambda k: told[k][0]):
        m, l, w, s, x, q, task = k.split(' ')
        a, low, high = told[k]
        o += [t(550, y + 21, '%s %s, %s, %s, at %s%s' % (m.capitalize(), l, WAY[w], TASK[task], SHARE[s], ', with note' if x == '1' else ''), 15, END),
              '<rect x="%.1f" y="%d" width="%.1f" height="16" rx="8" fill="#c9daf3"/><path d="M%.1f %dv22" stroke="#1f5fbf" stroke-width="4"/>' % (X(low), y + 8, X(high) - X(low), X(a), y + 5)]
        o += ['<circle cx="%.1f" cy="%d" r="6.5" fill="%s" stroke="#fff" stroke-width="1.5"/>' % (X(v), y + 16, '#16161a' if low <= v <= high else '#c2410c') for v in seen.get(k, [])]
        y += 30
    o.append(t(20, y + 34, 'Seconds until the first word; each step to the right is a multiple. One run (Sonnet, Steering) never spoke its answer, so it has no dot.', 15, SOFT))
    open(out, 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 %d" font-family="system-ui, sans-serif" fill="#16161a"><rect width="100%%" height="100%%" fill="#fff"/>%s</svg>' % (y + 52, '\n'.join(o)))


if __name__ == '__main__':
    main(*sys.argv[1:])
