"""Where do the seconds go? The way to the model, and the model itself.

  python3 split.py ../results/main.jsonl ../gallery/where-the-time-goes.svg              a bar for each way in
  python3 split.py ../results/main.jsonl ../gallery/where-the-time-goes-levels.svg --levels   a bar for each thinking level

Description only. Asked for after the results were seen, so it is not part of plan.md.
"""
import json, sys
from analysis import LEVELS, MODELS, NEVER, WAYS, first, median, median_interval

NAME = {'opus': 'Opus 5.6', 'sonnet': 'Sonnet 5.6', 'haiku': 'Haiku 5.5'}
WAY = {'key': 'Steering: send now', 'escape': 'Escape, then send', 'plugin': 'Plugin: hard'}


def main(src, out, levels=False):
    field, bars, name, head = ('level', LEVELS, {l: l for l in LEVELS}, 'Thinking level') if levels else ('way', WAYS, WAY, 'Way in')
    rows = [r for r in map(json.loads, open(src)) if 'right' in r and r.get('request_after') is not None and r.get('first', 99) >= r['request_after']]
    W, LEFT, SCALE, ROW = 1180, 210, 105 if levels else 200, 34
    t = lambda x, y, s, size=15, more='': '<text x="%.1f" y="%.1f" font-size="%d" %s>%s</text>' % (x, y, size, more, s)
    h = 118 + 3 * (len(bars) * ROW + 24) + 70
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" font-family="system-ui, sans-serif" fill="#1b1b1f">' % (W, h),
         '<rect width="100%" height="100%" fill="#ffffff"/>',
         t(20, 34, 'Where do the seconds go until the first word? By %s' % ('thinking level' if levels else 'way in'), 20, 'font-weight="700"'),
         '<rect x="20" y="54" width="16" height="16" fill="#e0913a"/>', t(42, 67, 'the way to the model: our typing, pauses, handing over'),
         '<rect x="470" y="54" width="16" height="16" fill="#2a78d6"/>', t(492, 67, 'the model: thinking and its first sentence')]
    y = 100
    print('| Model | %s | Runs | The way to the model | 95 %% interval | The model itself | 95 %% interval |\n|---|---|---|---|---|---|---|' % head)
    for m in (*MODELS, None):
        if m is None:
            break
        o.append(t(20, y + ROW * .66, NAME[m], 16, 'font-weight="700"'))
        for w in bars:
            g = [r for r in rows if r['model'] == m and r[field] == w]
            a = [r['request_after'] for r in g]
            b = [NEVER if r['silent'] else first(r) - r['request_after'] for r in g]
            ma, mb, ia, ib = median(a), median(b), median_interval(a), median_interval(b)
            print('| %s | %s | %d | %.2f s | %.2f to %.2f | %.2f s | %.2f to %.2f |' % (NAME[m], name[w], len(g), ma, *ia, mb, *ib))
            o += [t(LEFT - 12, y + ROW * .66, name[w], 15, 'text-anchor="end" fill="#55555e"'),
                  '<rect x="%d" y="%.1f" width="%.1f" height="%d" fill="#e0913a"/>' % (LEFT, y + 4, ma * SCALE, ROW - 9),
                  '<rect x="%.1f" y="%.1f" width="%.1f" height="%d" rx="3" fill="#2a78d6"/>' % (LEFT + ma * SCALE + 2, y + 4, mb * SCALE, ROW - 9),
                  t(LEFT + ma * SCALE / 2, y + ROW * .64, '%.1f' % ma, 14, 'text-anchor="middle" fill="#1b1b1f"'),
                  t(LEFT + ma * SCALE + 2 + mb * SCALE / 2, y + ROW * .64, '%.1f s' % mb, 14, 'text-anchor="middle" fill="#ffffff"')]
            y += ROW
        y += 24
    o.append(t(20, y + 14, 'Each number is the median (the middle one) of 30 runs, over all three ways in and both sentences.' if levels else 'Each number is the median (the middle one) of 50 runs, over all thinking levels and both sentences.', 14, 'fill="#55555e"'))
    open(out, 'w').write('\n'.join(o + ['</svg>']))


if __name__ == '__main__':
    main(*sys.argv[1:3], levels='--levels' in sys.argv)
