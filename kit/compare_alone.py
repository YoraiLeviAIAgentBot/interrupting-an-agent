"""The 60 runs that nobody interrupts: how long does each task take, and may we calculate the usual time as (model and level) x (task)?   Written while they ran, before looking.

  python3 compare_alone.py ../results/small.jsonl ../gallery/alone.svg
  python3 compare_alone.py ../results/undisturbed.jsonl ../gallery/undisturbed.svg      the same picture for the 90 runs with the new start

Rule: the calculation fits if a typical run is at most 21 % off it (0.19 on the log scale). A task under 8 seconds at Opus medium has no usable quarter.
"""
import json, math, sys
from statistics import mean

MODELS, LEVELS = ('opus', 'sonnet', 'haiku'), ('low', 'medium', 'high', 'xhigh', 'max')
NAMES = {'multiply': 'multiplication', 'walk': 'walk on a grid', 'seats': 'seating puzzle', 'route': 'shortest route'}
COLOR = {'multiply': '#1f5fbf', 'walk': '#b85c00', 'seats': '#1d7a3e', 'route': '#7b3fc4'}


def main(source, out):
    runs = [r for r in map(json.loads, open(source)) if r['kind'] == 'alone' and r['state'] == 'counts']
    done = [r for r in runs if r.get('calculated_for') and not (r.get('part') != 'twice' and (r['model'], r['level'], r['task']) == ('haiku', 'max', 'walk'))]    # this one had calculated 17,290 tokens before it said "I am starting"
    for n in set(NAMES) - {r['task'] for r in runs}:
        del NAMES[n]
    cell, task, y = {}, {}, [math.log(r['calculated_for']) for r in done]
    key = lambda r: (r['model'], r['level'])
    for _ in range(300):
        for k in {key(r) for r in done}:
            cell[k] = mean(q - task.get(r['task'], 0) for q, r in zip(y, done) if key(r) == k)
        for n in {r['task'] for r in done}:
            task[n] = mean(q - cell[key(r)] for q, r in zip(y, done) if r['task'] == n)
    off = [q - cell[key(r)] - task[r['task']] for q, r in zip(y, done)]
    left = math.sqrt(sum(q * q for q in off) / (len(done) - len(cell) - len(task) + 1))
    print('%d runs, %d with a time that counts, %d right; left over %.3f (a typical run %.0f %% off) -> %s' % (len(runs), len(done), sum(r['right'] for r in done), left, 100 * math.exp(left) - 100, 'fits' if left <= .19 else 'DOES NOT FIT'))
    for n in NAMES:
        g = [r for r in runs if r['task'] == n]
        print(n, 'right %d of %d' % (sum(bool(r.get('right')) for r in g), len(g)), {'%s %s' % key(r): (r.get('calculated_for') and round(r['calculated_for'], 1), r.get('right')) for r in sorted(g, key=lambda r: (MODELS.index(r['model']), LEVELS.index(r['level'])))})
    t = lambda x, y, s, size=17, more='': '<text x="%.1f" y="%.1f" font-size="%d" %s>%s</text>' % (x, y, size, more, s)
    B, MID, END, SOFT = 'font-weight="700"', 'text-anchor="middle"', 'text-anchor="end"', 'fill="#45454d"'
    top = max(r['calculated_for'] for r in done)
    ticks = [v for v in (1, 2, 5, 10, 20, 50, 100, 200, 400) if v <= top * 1.3]
    low = min(r['calculated_for'] for r in done) * .85
    X = lambda s: 230 + 1080 * math.log(s / low) / math.log(top * 1.1 / low)
    o = [t(20, 40, 'How long does each task take when nobody interrupts?', 27, B), t(20, 72, 'Seconds from “I am starting” to the result. One dot is one run. From one line to the next it is about twice as long.')]
    for i, n in enumerate(NAMES):
        o += ['<circle cx="%d" cy="100" r="8" fill="%s"/>' % (238 + i * 190, COLOR[n]), t(252 + i * 190, 106, NAMES[n], 16)]
    y = 150
    o += ['<path d="M%.1f 124V%d" stroke="#e2e2e8"/>' % (X(v), y + 15 * 30 + 26) for v in ticks if v >= low] + [t(X(v), y + 15 * 30 + 48, '%d s' % v, 14, MID + ' ' + SOFT) for v in ticks if v >= low]
    for m in MODELS:
        for l in LEVELS:
            o.append(t(212, y + 5, '%s, %s' % (m.capitalize(), l), 16, END + (' ' + B if l == 'low' else '')))
            for r in done:
                if key(r) == (m, l):
                    c = COLOR[r['task']]
                    o.append('<circle cx="%.1f" cy="%d" r="8" fill="%s" stroke="%s" stroke-width="2"/>' % (X(r['calculated_for']), y + 5 * (list(NAMES).index(r['task']) - 1.5), c if r['right'] else '#fff', '#fff' if r['right'] else c))
            y += 30
        y += 18
    open(out, 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 %d" font-family="system-ui, sans-serif" fill="#16161a"><rect width="100%%" height="100%%" fill="#fff"/>%s</svg>' % (y + 50, '\n'.join(o)))


if __name__ == '__main__':
    main(*sys.argv[1:3])
