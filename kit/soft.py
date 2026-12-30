"""How long would the soft ways wait at every model and level? python3 soft.py ../results ../gallery/soft-ways.svg

An ESTIMATE, not a measurement. A soft message (Steering, Plugin: gentle, Monitor) waits until the thought is finished. So:
wait = whole sum of an uninterrupted run - 4 seconds already calculated + the model's own time to answer (median, main series).
Check: the same rule with 6 seconds, Opus medium, against the 15 soft runs of the ways series.
"""
import json, sys
from analysis import LEVELS, first, median

NAME = {'opus': 'Opus 5.6', 'sonnet': 'Sonnet 5.6', 'haiku': 'Haiku 5.5'}
LEFT, S = 210, 12.4


def main(d, out):
    runs, base, ways = ([json.loads(l) for l in open('%s/%s.jsonl' % (d, n))] for n in ('main', 'baseline', 'ways'))
    t = lambda x, y, s, size=16, more='': '<text x="%.1f" y="%.1f" font-size="%d" %s>%s</text>' % (x, y, size, more, s)
    bold, right, soft, mid = 'font-weight="700"', 'text-anchor="end"', 'fill="#45454d"', 'text-anchor="middle"'
    X = lambda s: LEFT + s * S
    whole = lambda m, l: [r['calculated_for'] for r in base if (r['model'], r['level']) == (m, l)]
    o, y, end = [], 190, 83
    for m in ('opus', 'sonnet', 'haiku'):
        o.append(t(20, y, NAME[m], 21, bold))
        y += 14
        for l in LEVELS:
            g = [r for r in runs if (r['model'], r['level'], r['sentence']) == (m, l, 'how far') and 'right' in r]
            own = median([first(r) - r['request_after'] for r in g])
            hard = sorted(first(r) for r in g if r['way'] == 'plugin')
            est = sorted(max(0, w - 4) + own for w in whole(m, l))
            assert len(hard) == len(est) == 5
            o.append(t(LEFT - 14, y + 27, l, 16, right + ' ' + bold))
            for v, c, light, dy, what in ((hard, '#1f5fbf', '#9db9e6', 0, 'measured'), (est, '#b85c00', 'url(#h)', 19, 'estimated')):
                a, b = v[2], min(v[-1], end)
                o += ['<rect x="%.1f" y="%d" width="%.1f" height="17" fill="%s"/>' % (X(0), y + dy, a * S, light), '<path d="M%.1f %dH%.1f" stroke="%s" stroke-width="2"/>' % (X(v[0]), y + dy + 8, X(b), c)]
                o += ['<circle cx="%.1f" cy="%.1f" r="4" fill="%s" stroke="#fff"/>' % (X(q), y + dy + 8, c) for q in v if q <= end]
                more = sum(q > end for q in v)
                o.append(t(X(b) + 10, y + dy + 14, '%s s' % ('%.1f' % a if what == 'measured' else 'about %.0f' % a) + (' (%d later)' % more if more else ''), 15, bold + ' fill="%s"' % c))
            y += 46
            print(m, l, 'hard %.1f' % hard[2], 'soft about %.1f (%.1f to %.1f)' % (est[2], est[0], est[-1]))
        y += 34
    bottom = y - 26
    lines = ['<path d="M%.1f 168V%d" stroke="#e2e2e8"/>' % (X(s), bottom) for s in range(0, end + 1, 10)] + [t(X(s), bottom + 18, '%d s' % s, 14, mid + ' ' + soft) for s in range(0, end + 1, 10)]
    real = sorted(r['answer_after'] for r in ways if r['state'] == 'think' and r['way'] in ('enter', 'plugin-gentle', 'monitor'))
    answer = median([r['answer_after'] - r['arrived_after'] for r in ways if r['state'] == 'think' and r['way'] in ('enter', 'plugin-gentle', 'monitor')])
    guess = sorted(max(0, w - 6) + answer for w in whole('opus', 'medium'))
    print('check: estimated', guess, 'measured', real)
    y = bottom + 60
    o += [t(20, y, 'Does the estimate hold? One check: Opus at medium, cut in after about six seconds', 19, bold),
          t(20, y + 28, 'Estimated: %.1f s (%.1f to %.1f). Measured in 15 soft runs: %.1f s (%.1f to %.1f).' % (guess[2], guess[0], guess[-1], median(real), real[0], real[-1]), 17),
          t(20, y + 58, 'The time to answer is taken from the same 15 runs, so only the rest of the thought is really checked. Drawn before the big round, which measured the soft ways everywhere.', 15, soft),
          t(20, y + 80, 'It depends on the task: a longer thought means a longer wait.', 15, soft),
          t(20, y + 102, 'Estimate: the whole sum of five undisturbed runs, less the four seconds already calculated, plus the time the model needs to answer.', 15, soft)]
    head = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 %d" font-family="system-ui, sans-serif" fill="#16161a">' % (y + 126), '<defs><pattern id="h" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="8" height="8" fill="#f6e3cd"/><rect width="3" height="8" fill="#dda56a"/></pattern></defs><rect width="100%" height="100%" fill="#ffffff"/>',
            t(20, 40, 'Hard or soft: how long do you wait while the agent is thinking?', 27, bold), t(20, 70, 'It has been calculating for four seconds. Somebody asks “Wait, how far are you?” Seconds until the first word, middle of five.'),
            '<rect x="20" y="92" width="34" height="18" fill="#9db9e6"/>', t(64, 107, 'Plugin: hard, measured. The thought is stopped.'), '<rect x="480" y="92" width="34" height="18" fill="url(#h)"/>', t(524, 107, 'The soft ways, estimated. The thought is finished first.'),
            '<circle cx="28" cy="134" r="5" fill="#16161a"/>', t(42, 139, 'blue dot: one run. Orange dot: calculated from one run that nobody interrupted.')]
    open(out, 'w').write('\n'.join(head + lines + o + ['</svg>']))


if __name__ == '__main__':
    main(*sys.argv[1:3])
