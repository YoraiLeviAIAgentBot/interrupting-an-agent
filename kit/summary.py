"""The findings in one small picture: python3 summary.py ../results/main.jsonl ../gallery/findings.svg

After the question, Opus and Sonnet. Grey: the way in (median). Blue: 4 of 5 runs of low to xhigh had answered as expected. Red: the same at max.
Asked for after the results were seen; not part of plan.md. The evidence is in time-budget.svg.
"""
import json, sys
from analysis import LEVELS, NEVER, first, median
from budget_map import BARS, DOT, NAME, edge, share


def main(src, out):
    rows = [r for r in map(json.loads, open(src)) if 'right' in r and r.get('request_after') is not None and (r['silent'] or first(r) >= r['request_after'])]
    W, LEFT, S, y = 1400, 230, 118, 150
    t = lambda x, y, s, size=16, more='': '<text x="%.1f" y="%.1f" font-size="%s" %s>%s</text>' % (x, y, size, more, s)
    bold, mid, right = 'font-weight="700"', 'text-anchor="middle"', 'text-anchor="end"'
    X, o = lambda v: LEFT + v * S, []
    fit = lambda m, w, levels: edge(sorted((first(r), r['right'] is True) for r in rows if (r['model'], r['way'], r['sentence']) == (m, w, 'how far') and r['level'] in levels))
    for m in ('opus', 'sonnet'):
        o.append(t(20, y + 22, NAME[m], 20, bold))
        y += 36
        for w in BARS[1:]:
            a, b, c = share(rows, w, model=m, sentence='how far')[0], fit(m, w, LEVELS[:-1]), fit(m, w, LEVELS[-1:])
            o += [t(LEFT - 14, y + 27, NAME[w], 18, right)]
            for p, q, color in ((0, a, '#4a4a57'), (a, b, '#2a6cc0'), (b, c, '#f0a3ab')):
                o.append('<rect x="%.1f" y="%d" width="%.1f" height="40" fill="%s"/>' % (X(p), y, (q - p) * S - 2, color))
            o += [t(X(a) - 8, y + 27, '%.1f' % a, 17, right + ' fill="#ffffff" ' + bold), t(X(b) - 10, y + 27, '%.1f s' % b, 19, right + ' fill="#ffffff" ' + bold), t(X(c) - 10, y + 27, '%.1f s' % c, 19, right + ' fill="#7d1020" ' + bold)]
            y += 48
        y += 16
    o += [t(20, y + 26, 'Up to xhigh, 4 of 5 answers come within 4 seconds, whatever the way in. Max breaks out: 6 to 8 seconds.', 20, bold)]
    # why: two small charts on the same scale, one column for each thinking level
    y += 100
    o += [t(20, y, 'Why? The wait has two parts, and the thinking level only changes the second.', 27, bold), t(20, y + 40, 'Getting the words in: the same at every level', 19, bold), t(760, y + 40, 'The model alone: rises slowly, then jumps at max', 19, bold)]
    base, H = y + 268, 28
    def columns(x, name, values):
        out = [t(x + 95, base + 48, name, 17, mid + ' ' + bold)]
        for i, (l, v) in enumerate(zip(LEVELS, values)):
            out += ['<rect x="%d" y="%.1f" width="34" height="%.1f" fill="%s"/>' % (x + 38 * i, base - v * H, v * H, DOT[l]), t(x + 38 * i + 17, base - v * H - 6, '%.1f' % v, 15, mid + ' ' + bold), t(x + 38 * i + 17, base + 18, {'medium': 'med'}.get(l, l), 12, mid + ' fill="#45454d"')]
        return out
    for k, w in enumerate(BARS[1:]):
        o += columns(20 + 225 * k, NAME[w], [median([r['request_after'] for r in rows if (r['way'], r['level']) == (w, l)]) for l in LEVELS])
    for k, m in enumerate(('opus', 'sonnet')):
        o += columns(760 + 225 * k, NAME[m], [median([NEVER if r['silent'] else first(r) - r['request_after'] for r in rows if (r['model'], r['level'], r['sentence']) == (m, l, 'how far')]) for l in LEVELS])
    o += ['<path d="M20 %dH680M760 %dH1180" stroke="#16161a" stroke-width="1.5"/>' % (base, base), t(1200, base - 60, 'seconds,', 15, 'fill="#45454d"'), t(1200, base - 40, 'middle run', 15, 'fill="#45454d"'),
          t(20, base + 88, 'Up to xhigh, the way in and the thinking level count about the same: roughly a second each. Max is what is slow.', 20, bold)]
    y = base - 24
    o.append(t(20, y + 148, 'One task, one question, blue rests on 20 runs, max on 5: trust the big differences, not the tenths.', 15, 'fill="#45454d"'))
    o.append(t(20, y + 170, 'Blue mixes low to xhigh in equal parts; Sonnet with the Escape way at xhigh alone needed 4.7 s.', 15, 'fill="#45454d"'))
    head = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" font-family="system-ui, sans-serif" fill="#16161a">' % (W, y + 212), '<rect width="100%" height="100%" fill="#ffffff"/>',
            t(20, 44, 'Somebody cuts in with a question. How long until the agent answers?', 27, bold)]
    x = 20
    for color, words, wide in (('#4a4a57', 'getting the words in', 230), ('#2a6cc0', 'thinking at low to xhigh: 4 of 5 have answered', 440), ('#f0a3ab', 'thinking at max: 4 of 5 have answered', 0)):
        head += ['<rect x="%d" y="78" width="24" height="24" rx="4" fill="%s"/>' % (x, color), t(x + 34, 96, words, 17)]
        x += wide
    o.append(t(20, y + 192, 'The lower charts show the middle run; 30 runs for each column on the left, 15 on the right. Haiku is left out: it often stopped and waited.', 15, 'fill="#45454d"'))
    open(out, 'w').write('\n'.join(head + o + ['</svg>']))


if __name__ == '__main__':
    main(*sys.argv[1:3])
