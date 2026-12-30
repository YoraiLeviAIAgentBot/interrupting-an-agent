"""Is the thought lost? How long the sum takes after "Wait, how far are you?", against the same sum without an interruption.

  python3 lost.py ../results ../gallery/what-an-interruption-costs.svg

Only runs that went on. Haiku and level max are left out of the picture: too many of their runs were still working when we
stopped them after 22 seconds, or did not go on at all. The table has them.
"""
import json, sys
from analysis import LEVELS, MODELS, NEVER, median

NAME = {'opus': 'Opus 5.6', 'sonnet': 'Sonnet 5.6', 'haiku': 'Haiku 5.5'}


def main(d, out):
    runs, base = ([json.loads(l) for l in open('%s/%s.jsonl' % (d, n))] for n in ('main', 'baseline'))
    W, LEFT, SCALE = 1180, 230, 32
    t = lambda x, y, s, size=16, more='': '<text x="%.1f" y="%.1f" font-size="%d" %s>%s</text>' % (x, y, size, more, s)
    grey, bold, right = 'fill="#55555e"', 'font-weight="700"', 'text-anchor="end"'
    o, y = [], 150
    print('| Model | Level | Whole sum, never interrupted (median) | From the first word after the interruption to the number (median) | Runs that went on | of them stopped by us while still working |\n|---|---|---|---|---|---|')
    for m in MODELS:
        if m != 'haiku':
            o.append(t(20, y + 20, NAME[m], 17, bold))
        for l in LEVELS:
            w = [r['calculated_for'] for r in base if (r['model'], r['level']) == (m, l)]
            v = [r['number_after'] - r['first'] if r.get('number_after') is not None else NEVER
                 for r in runs if r.get('right') and (r['model'], r['level'], r['sentence']) == (m, l, 'how far')]
            a, b, cut = median(w), median(v), v.count(NEVER)
            print('| %s | %s | %.1f s | %s | %d | %d |' % (NAME[m], l, a, 'longer than we waited' if b == NEVER else '%.1f s' % b, len(v), cut))
            if m == 'haiku' or l == 'max':
                continue
            o.append(t(LEFT - 14, y + 26, l, 16, right))
            for q, x, c in ((0, a, '#9a9aa5'), (1, b, '#2a78d6')):
                o += ['<rect x="%d" y="%d" width="%.1f" height="18" fill="%s"/>' % (LEFT, y + 2 + q * 20, x * SCALE, c), t(LEFT + x * SCALE + 10, y + 17 + q * 20, '%.1f s' % x, 15, bold)]
            e = LEFT + (a - 4) * SCALE
            o.append('<path d="M%.1f %dv24" stroke="#c2410c" stroke-width="3.5"/>' % (e, y + 19))
            y += 54
        if m != 'haiku':
            y += 16
    top = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" font-family="system-ui, sans-serif" fill="#1b1b1f">' % (W, y + 40), '<rect width="100%" height="100%" fill="#ffffff"/>',
           t(20, 36, 'A quick question costs the whole thought: afterwards the sum takes as long as from the start', 22, bold),
           '<rect x="20" y="58" width="16" height="16" fill="#9a9aa5"/>', t(44, 72, 'the whole sum, never interrupted'),
           '<rect x="330" y="58" width="16" height="16" fill="#2a78d6"/>', t(354, 72, 'after “Wait, how far are you?”: from its answer to the number'),
           '<path d="M28 88v22" stroke="#c2410c" stroke-width="3.5"/>', t(44, 105, 'where blue would end if the 4 seconds of thinking before the interruption had been kept')]
    o.append(t(20, y + 14, 'Medians. Grey: 5 runs each. Blue: 15 runs each.', 14, grey))
    open(out, 'w').write('\n'.join(top + o + ['</svg>']))


if __name__ == '__main__':
    main(*sys.argv[1:3])
