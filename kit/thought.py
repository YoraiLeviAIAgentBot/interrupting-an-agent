"""Is the thought kept or lost? python3 thought.py ../results ../gallery/is-the-thought-lost.svg

Each run after "Wait, how far are you?": time from its answer to the number, minus the median of the same sum without an interruption.
Zero: as long as the whole sum. Minus four: the four seconds of thinking before the interruption were kept.
Haiku and level max are left out, as in lost.py. Asked for after the results were seen; description only.
"""
import json, sys
from analysis import MODELS, median

NAME = {'opus': 'Opus 5.6', 'sonnet': 'Sonnet 5.6'}
LEVELS = ['low', 'medium', 'high', 'xhigh']
WAYS = [('plugin', 'Plugin: hard', '#7b3fc4'), ('key', 'Steering: send now', '#1477b8'), ('escape', 'Escape, then send', '#c86a00')]
ZERO, S = 600, 78


def num(v):
    return '0.0' if abs(v) < .05 else '%+.1f' % v


def main(d, out):
    runs, base = ([json.loads(l) for l in open('%s/%s.jsonl' % (d, n))] for n in ('main', 'baseline'))
    t = lambda x, y, s, size=16, more='': '<text x="%.1f" y="%.1f" font-size="%d" %s>%s</text>' % (x, y, size, more, s)
    bold, mid, right, soft = 'font-weight="700"', 'text-anchor="middle"', 'text-anchor="end"', 'fill="#45454d"'
    X = lambda s: ZERO + s * S
    o, y, every = [], 220, []
    for m in ('opus', 'sonnet'):
        o.append(t(20, y + 6, NAME[m], 21, bold))
        y += 22
        for l in LEVELS:
            whole = sorted(r['calculated_for'] for r in base if (r['model'], r['level']) == (m, l))
            zero = median(whole)
            o += ['<rect x="%.1f" y="%d" width="%.1f" height="66" rx="5" fill="#dfdfe6"/>' % (X(whole[0] - zero), y, (whole[-1] - whole[0]) * S), t(20, y + 30, l, 18, bold), t(20, y + 52, 'whole sum %.1f s' % zero, 14, soft)]
            for i, (w, label, color) in enumerate(WAYS):
                v = sorted(r['number_after'] - r['first'] - zero for r in runs if r.get('right') and (r['model'], r['level'], r['sentence'], r['way']) == (m, l, 'how far', w))
                assert len(v) == 5, (m, l, w, len(v))
                every += v
                c = y + 13 + 20 * i
                o += [t(276, c + 5, label, 13, right), '<path d="M%.1f %dH%.1f" stroke="%s" stroke-width="2"/>' % (X(v[0]), c, X(v[-1]), color)]
                o += ['<circle cx="%.1f" cy="%d" r="5" fill="%s"/>' % (X(s), c, color) for s in v]
                o += ['<circle cx="%.1f" cy="%d" r="9" fill="none" stroke="#16161a" stroke-width="2"/>' % (X(v[2]), c), t(X(v[0]) - 12, c + 5, num(v[0]), 13, right + ' ' + soft), t(X(v[-1]) + 12, c + 5, num(v[-1]), 13, soft)]
            y += 78
        y += 34
    end = y - 20
    near = sum(v > -2 for v in every)
    lines = ['<path d="M%.1f 186V%d" stroke="#c2410c" stroke-width="3" stroke-dasharray="8 6"/>' % (X(-4), end), '<path d="M%.1f 186V%d" stroke="#16161a" stroke-width="3"/>' % (X(0), end)]
    lines += ['<path d="M%.1f 200V%d" stroke="#ececf0"/>' % (X(s), end) for s in (-3, -2, -1, 1, 2, 3, 4, 5, 6, 7)]
    o += [t(X(s), end + 22, '%+d s' % s if s else '0', 14, mid + ' ' + soft) for s in range(-4, 8)]
    o += [t(20, end + 62, '%d of %d runs lie nearer to “started again” than to “thought kept”.' % (near, len(every)), 20, bold),
          t(20, end + 90, 'We cannot see the thoughts; only the times suggest it. The zero line rests on five runs for each level, and those differ by up to %.1f seconds.' % max(
              max(r['calculated_for'] for r in base if (r['model'], r['level']) == (m, l)) - min(r['calculated_for'] for r in base if (r['model'], r['level']) == (m, l)) for m in NAME for l in LEVELS), 15, soft),
          t(20, end + 112, 'Some lie far to the right: they needed even longer than for the whole sum. We don’t know why.', 15, soft),
          t(20, end + 134, 'Left out: Haiku, which often did not go on, and level max, because too many runs were still working when we stopped them.', 15, soft)]
    print(near, len(every))
    head = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 %d" font-family="system-ui, sans-serif" fill="#16161a">' % (end + 156), '<rect width="100%" height="100%" fill="#ffffff"/>',
            t(20, 40, 'Does it keep its thought when somebody asks “Wait, how far are you?”', 27, bold),
            t(20, 72, 'It had been calculating for four seconds. It answers, then goes on. How much longer does it need than for the whole sum in one go?'),
            '<circle cx="28" cy="102" r="5" fill="#16161a"/>', t(42, 107, 'one run'), '<circle cx="140" cy="102" r="9" fill="none" stroke="#16161a" stroke-width="2"/>', t(158, 107, 'the middle run of five'),
            '<rect x="350" y="91" width="40" height="22" rx="4" fill="#dfdfe6"/>', t(400, 107, 'the same sum, nobody interrupted: quickest to slowest of five'),
            t(X(-4), 152, 'Thought kept:', 17, mid + ' fill="#c2410c" ' + bold), t(X(-4), 174, '4 seconds less', 16, mid + ' fill="#c2410c"'),
            t(X(0), 152, 'Started again:', 17, mid + ' ' + bold), t(X(0), 174, 'as long as the whole sum', 16, mid)]
    open(out, 'w').write('\n'.join(head + lines + o + ['</svg>']))


if __name__ == '__main__':
    main(*sys.argv[1:3])
