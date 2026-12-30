"""Model, thinking level and sentence belong together, so they are shown together: 30 combinations, nothing mixed.

  python3 together.py ../results/main.jsonl ../gallery/model-level-sentence.svg

The model's own time: the clock starts when the model is asked anew, so our typing is not in it. Only the three ways in are
put together (15 runs in each combination), because the way in hardly changes this time; the second table shows that.
Description only. Asked for after the results were seen, so it is not part of plan.md.
"""
import json, sys
from analysis import LEVELS, MODELS, NEVER, SENTENCES, first, median, median_interval

NAME = {'opus': 'Opus 5.6', 'sonnet': 'Sonnet 5.6', 'haiku': 'Haiku 5.5'}
SAID = {'how far': '“Wait, how far are you?”', 'leave': '“Leave that”'}


def main(src, out):
    rows = [r for r in map(json.loads, open(src)) if 'right' in r and r.get('request_after') is not None and (r['silent'] or first(r) >= r['request_after'])]
    own = lambda r: NEVER if r['silent'] else first(r) - r['request_after']
    W, LEFT, CW, CH, GAP, TOP = 1400, 140, 112, 92, 70, 214
    t = lambda x, y, s, size=15, more='': '<text x="%.1f" y="%.1f" font-size="%d" %s>%s</text>' % (x, y, size, more, s)
    grey, bold, mid = 'fill="#45454d"', 'font-weight="700"', 'text-anchor="middle"'
    H = TOP + 3 * CH + 76
    shade = lambda q: '#bfe8cd' if round(q, 1) <= 2 else '#ffe08a' if round(q, 1) <= 4 else '#f58f7c'
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" font-family="system-ui, sans-serif" fill="#1b1b1f">' % (W, H), '<rect width="100%" height="100%" fill="#ffffff"/>',
         t(20, 40, 'Two things make you wait: a question, and thinking at max. The model matters only there.', 25, bold),
         t(20, 74, 'Seconds until the first word after an interruption', 17)]
    for k, (q, words) in enumerate(((1, 'up to 2 seconds'), (3, '2 to 4 seconds'), (9, 'more than 4 seconds'))):
        o += ['<rect x="%d" y="96" width="22" height="22" rx="4" fill="%s"/>' % (20 + k * 200, shade(q)), t(50 + k * 200, 113, words, 16)]
    print('| Said | Model | %s |\n|---|---|%s' % (' | '.join(LEVELS), '---|' * 5))
    for p, s in enumerate(SENTENCES):
        x0 = LEFT + p * (5 * CW + GAP)
        o.append(t(x0 + 2.5 * CW, 166, {'how far': 'A question: ', 'leave': 'An order: '}[s] + SAID[s], 19, mid + ' ' + bold))
        o += [t(x0 + (i + .5) * CW, 200, l, 16, mid) for i, l in enumerate(LEVELS)]
        for k, m in enumerate(MODELS):
            cells, y = [], TOP + k * CH
            if p == 0:
                o.append(t(20, y + CH / 2 + 5, NAME[m], 17, bold))
            for i, l in enumerate(LEVELS):
                v = [own(r) for r in rows if (r['model'], r['level'], r['sentence']) == (m, l, s)]
                q, (a, b) = median(v), median_interval(v)
                o += ['<rect x="%.1f" y="%.1f" width="%d" height="%d" rx="6" fill="%s"/>' % (x0 + i * CW + 2, y + 2, CW - 4, CH - 4, shade(q)),
                      t(x0 + (i + .5) * CW, y + 48, '%.1f' % q, 28, mid + ' ' + bold), t(x0 + (i + .5) * CW, y + 72, '%.1f to %.1f' % (a, b), 14, mid + ' ' + grey)]
                cells.append('%.1f s (%.1f to %.1f)' % (q, a, b))
            print('| %s | %s | %s |' % (SAID[s], NAME[m], ' | '.join(cells)))
    o += [t(20, H - 38, 'The model’s own time, without our typing. Big number: the median, the middle one of 15 runs. Small numbers: half of the runs lie between them.', 14, grey),
          t(20, H - 16, 'The limits of 2 and 4 seconds are ours. The three ways in are put together; they add 0.4 (plugin), 1.0 (key) or 1.5 seconds (Escape) to every field.', 14, grey)]
    open(out, 'w').write('\n'.join(o + ['</svg>']))
    key = ('model', 'level', 'sentence', 'block')
    by = {(r['way'],) + tuple(r[q] for q in key): own(r) for r in rows}
    print('\nMay the three ways be put together? The model\'s own time against the plugin, median over pairs:\n\n| | Steering: send now | Escape, then send |\n|---|---|---|')
    for name, at, values in (('all', 1, [None]), ('model', 1, MODELS), ('level', 2, LEVELS), ('sentence', 3, SENTENCES)):
        for value in values:
            c = []
            for w in ('key', 'escape'):
                d = [0 if by[('plugin',) + k[1:]] == v else v - by[('plugin',) + k[1:]] for k, v in by.items()
                     if k[0] == w and ('plugin',) + k[1:] in by and value in (None, k[at])]
                c.append('%+.2f s (%+.2f to %+.2f)' % (median(d), *median_interval(d)))
            print('| %s | %s |' % (value or 'all', ' | '.join(c)))


if __name__ == '__main__':
    main(*sys.argv[1:3])
