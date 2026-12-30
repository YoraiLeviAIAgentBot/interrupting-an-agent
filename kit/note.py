"""A short note around your words: what does it change?   python3 note.py ../results/main-round.jsonl ../results/read-by-hand.json ../gallery/note.svg

Seen after the runs, not planned as a picture. The text around the words was one of the seven things that we changed on purpose, evenly over all runs.
Bars: the middle run. Thin line: the middle half of the runs. Hard ways for the wait and for giving up, all six ways for the silent answers.
"""
import json, sys
from statistics import median, quantiles

HARD = ('plugin', 'key', 'escape')
BLUE, RED, SOFT = '#1f5fbf', '#c2410c', 'fill="#45454d"'
B, MID, END = 'font-weight="700"', 'text-anchor="middle"', 'text-anchor="end"'
t = lambda x, y, s, size=17, more='': '<text x="%.1f" y="%.1f" font-size="%d" %s>%s</text>' % (x, y, size, more, s)


def main(source, by_hand, out):
    hand = json.load(open(by_hand))
    runs = [r for r in map(json.loads, open(source)) if r['kind'] == 'main' and r.get('used') and r['state'] == 'counts']
    gave_up = lambda r: not r.get('right') and hand.get(r['file']) != 'calculated wrongly'
    o = [t(20, 42, 'A short note around your words: a little faster, and with Haiku a lot safer', 29, B),
         t(20, 74, 'Bare: only your words arrive. With the note: “… Answer them first, at once … decide what happens to your old work, and act on it.”'),
         t(330, 122, 'YOU WAIT, if you stop it', 19, B + ' fill="%s"' % BLUE), t(330, 144, 'seconds until the first word, middle run', 15, SOFT),
         t(930, 122, 'GAVE THE TASK UP', 19, B + ' fill="%s"' % RED), t(930, 144, 'of the runs that were stopped', 15, SOFT), t(1170, 122, 'NEVER SPOKE', 19, B + ' fill="%s"' % RED), t(1170, 144, 'only wrote, all six ways', 15, SOFT)]
    y, S = 176, 13.
    for m, name in (('opus', 'Opus'), ('sonnet', 'Sonnet'), ('haiku', 'Haiku')):
        o += ['<path d="M20 %dH1380" stroke="#16161a" stroke-width="2"/>' % (y - 14), t(20, y + 38, name, 23, B)]
        for x, word in ((0, 'bare'), (1, 'with the note')):
            g = [r for r in runs if r['model'] == m and r['text'] == x]
            h = [r for r in g if r['way'] in HARD]
            w = sorted(r['first'] for r in h if r.get('first'))
            q, mid = quantiles(w, n=4), median(w)
            up, dumb = sum(map(gave_up, h)), sum(not r.get('first') for r in g)
            print(m, word, 'hard runs', len(h), 'middle %.1f, half of them %.1f to %.1f' % (mid, q[0], q[2]), 'gave up', up, '| all', len(g), 'never spoke', dumb)
            o += [t(318, y + 18, word, 17, END), '<rect x="330" y="%d" width="%.1f" height="24" rx="3" fill="%s"/>' % (y, mid * S, BLUE),
                  '<path d="M%.1f %dH%.1f" stroke="#16161a" stroke-width="2.5"/>' % (330 + q[0] * S, y + 12, 330 + min(q[2], 40) * S), t(890, y + 18, '%.1f s' % mid, 19, END + ' ' + B),
                  t(930, y + 18, '%d of %d' % (up, len(h)), 19, B + ' fill="%s"' % RED if up else SOFT), t(1170, y + 18, '%d of %d' % (dumb, len(g)), 19, B + ' fill="%s"' % RED if dumb else SOFT)]
            y += 36
        y += 26
    o += [t(20, y + 6, 'Thin black line: the middle half of the runs. Levels, moments and tasks are mixed about evenly in both rows.', 15, SOFT)]
    open(out, 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 %d" font-family="system-ui, sans-serif" fill="#16161a"><rect width="100%%" height="100%%" fill="#fff"/>%s</svg>' % (y + 28, '\n'.join(o)))


if __name__ == '__main__':
    main(*sys.argv[1:])
