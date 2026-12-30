"""The 120 runs in one picture: python3 ways_map.py ../results/ways.jsonl ../gallery/ways-in.svg

Six ways in against four moments, five runs each, every run a dot. Number: the middle run. Bracket: quickest to slowest.
Asked for after the results were seen; description only.
"""
import json, sys

WAYS = [('plugin', 'Plugin: hard'), ('key', 'Steering: send now'), ('escape', 'Escape, then send'), ('enter', 'Steering'), ('plugin-gentle', 'Plugin: gentle'), ('monitor', 'Monitor')]
MOMENTS = [('idle', 'It has nothing to do'), ('think', 'It is thinking'), ('write', 'It is writing'), ('command', 'It runs a command (20 s)')]
END, CW, S = 25, 300, 10.4


def main(src, out):
    rows = [json.loads(l) for l in open(src)]
    t = lambda x, y, s, size=17, more='': '<text x="%.1f" y="%.1f" font-size="%d" %s>%s</text>' % (x, y, size, more, s)
    bold = 'font-weight="700"'
    o = [t(20, 40, 'Which way in, at which moment? Seconds until the answer', 27, bold),
         t(20, 72, 'The new words: “What is 7 times 8?” Opus 5.6, level medium. Every dot is one run, five in each field. The number is the middle run.')]
    for c, (_, name) in enumerate(MOMENTS):
        o.append(t(220 + c * CW, 118, name, 19, bold))
    y = 150
    for i, (way, name) in enumerate(WAYS):
        color = '#1f5fbf' if i < 3 else '#b85c00'
        if i in (0, 3):
            y += 8 * i
            o.append(t(20, y + 8, ('These interrupt', 'These wait for a gap')[i // 3], 20, bold + ' fill="%s"' % color))
            y += 24
        o.append(t(200, y + 44, name, 18, 'text-anchor="end"'))
        for c, (moment, _) in enumerate(MOMENTS):
            v = sorted(r['answer_after'] for r in rows if (r['way'], r['state']) == (way, moment))
            assert len(v) == 5 and v[-1] <= END, (way, moment, v)
            x = lambda s: 220 + c * CW + s * S
            o.append('<rect x="%d" y="%d" width="%.0f" height="58" rx="6" fill="#f1f1f4"/>' % (x(0), y + 8, END * S))
            o.append('<rect x="%.1f" y="%d" width="%.1f" height="58" rx="6" fill="%s" opacity=".22"/>' % (x(0), y + 8, v[2] * S, color))
            o.append('<path d="M%.1f %dH%.1f" stroke="%s" stroke-width="2"/>' % (x(v[0]), y + 52, x(v[4]), color))
            o += ['<circle cx="%.1f" cy="%d" r="4.5" fill="%s"/>' % (x(s), y + 52, color) for s in v]
            o.append(t(min(max(x(v[2]), x(0) + 28), x(END) - 28), y + 36, '%.1f s' % v[2], 18, bold + ' text-anchor="middle"'))
        y += 70
    for c in range(4):
        o += [t(220 + c * CW + s * S, y + 24, '%d' % s, 13, 'text-anchor="middle" fill="#45454d"') for s in (0, 10, 20)]
    o += [t(20, y + 62, 'In these runs, only Plugin: hard was quick while it was thinking. With the other two interruptions, the old sum came first.', 20, bold),
          t(20, y + 90, 'Five runs are few. Escape had also put the old task back into the input line here.', 15, 'fill="#45454d"'),
          t(20, y + 112, 'Not so later: in the big experiment Opus answered first in all 29 stopped runs with bare words.', 15, 'fill="#45454d"')]
    head = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1420 %d" font-family="system-ui, sans-serif" fill="#16161a">' % (y + 132), '<rect width="100%" height="100%" fill="#ffffff"/>']
    open(out, 'w').write('\n'.join(head + o + ['</svg>']))


if __name__ == '__main__':
    main(*sys.argv[1:3])
