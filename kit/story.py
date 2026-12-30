"""The recordings of the story, each with a running clock and a line that says what is happening: python3 story.py ../gallery/story

The recording itself is the one in gallery/svg, unchanged; only a strip is put above it, and the last picture stays for three seconds.
Every one is the middle run of its five, chosen by the number, not by its looks. The two of the comparison: the middle whole sum, and the run shown first.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
HOLD, W, H, TOP = 3.0, 942, 657, 128
WAIT, DONE = '#c2410c', '#1d7a3e'


def read(name):
    return [json.loads(l) for l in open('%s/results/%s.jsonl' % (ROOT, name))]


def events(path):
    return [json.loads(l) for l in open('%s/recordings/%s.cast' % (ROOT, path)).read().splitlines()[1:]]


def strip(path, out, start, stop, before, during, after, unit='s'):
    """start, stop: seconds in the recording. The clock runs between them."""
    svg = open('%s/gallery/svg/%s.svg' % (ROOT, path)).read()
    old = float(re.search(r'dur="([\d.]+)s"', svg).group(1))
    dur = old + HOLD
    svg = re.sub(r'keyTimes="([^"]+)"', lambda m: 'keyTimes="%s"' % ';'.join('%.6g' % (float(v) * old / dur) for v in m.group(1).split(';')), svg)
    svg = svg.replace('dur="%gs"' % old, 'dur="%gs"' % dur)
    # a group and not an svg in the svg: browsers give each svg its own clock
    head, body = re.match(r'(<svg[^>]*>)(.*)</svg>\s*$', svg, re.S).groups()
    assert 'viewBox="0 0 %d %d"' % (W, H) in head and '<svg' not in body
    svg = '<g transform="translate(0 %d)">%s</g>' % (TOP, body)
    assert 'dur="%gs"' % dur in svg and 0 < start < stop <= old + .2, (path, start, stop, old)

    def show(a, b):
        times, values = [0], ['inline' if a <= 0 else 'none']
        for at, v in ((a, 'inline'), (b, 'none')):
            if 0 < at < dur:
                times.append(at / dur)
                values.append(v)
        return '<animate attributeName="display" values="%s" keyTimes="%s" dur="%gs" calcMode="discrete" repeatCount="indefinite"/>' % (';'.join(values), ';'.join('%.6g' % x for x in times), dur)
    text = lambda x, y, s, size, color, a, b, more='': '<text x="%d" y="%d" font-size="%d" fill="%s" font-weight="700" %s>%s%s</text>' % (x, y, size, color, more, s, show(a, b))
    x = lambda s: 20 + (W - 40) * s / dur
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" font-family="system-ui, sans-serif">' % (W, H + TOP), '<rect width="%d" height="%d" fill="#ffffff"/>' % (W, H + TOP),
         text(20, 44, before, 25, '#45454d', 0, start), text(20, 44, during, 25, WAIT, start, stop), text(20, 44, after, 25, DONE, stop, dur + 1)]
    right = 'text-anchor="end" style="font-variant-numeric:tabular-nums"'
    o.append(text(W - 20, 50, '0.0 s', 40, '#8a8a94', 0, start, right))
    n = int((stop - start) * 10)
    for i in range(n + 1):
        o.append(text(W - 20, 50, '%.1f s' % (i / 10), 40, WAIT, start + i / 10, min(stop, start + (i + 1) / 10), right))
    o.append(text(W - 20, 50, '%.1f s' % (stop - start), 40, DONE, stop, dur + 1, right))
    o += ['<rect x="%.1f" y="76" width="%.1f" height="18" fill="%s"/>' % (x(a), x(b) - x(a), c) for a, b, c in ((0, start, '#d4d4dc'), (start, stop, WAIT), (stop, dur, '#a9d8b8'))]
    o.append('<path d="M20 68V102" stroke="#16161a" stroke-width="4"><animateTransform attributeName="transform" type="translate" from="0 0" to="%d 0" dur="%gs" repeatCount="indefinite"/></path>' % (W - 40, dur))
    open(out, 'w').write('\n'.join(o) + svg + '</svg>')
    return stop - start


def mark(path):
    return next(e[0] for e in events(path) if e[1] == 'm' and e[2].startswith('interrupted'))


def main(out):
    os.makedirs(out, exist_ok=True)
    name = {'opus': 'Opus', 'haiku': 'Haiku'}
    ask, leave = 'Somebody asks: “Wait, how far are you?”', 'Somebody says: “No, leave that.”'
    rows = [r for r in read('main') if 'right' in r]
    index = []
    for file, m, l, w, s, after in [('goes-on', 'opus', 'medium', 'plugin', 'how far', 'It answers, and then goes on with the sum.'), ('stops', 'opus', 'medium', 'plugin', 'leave', 'It answers, and drops the sum.'),
                                    ('haiku-waits', 'haiku', 'medium', 'plugin', 'how far', 'It says it will go on, and then stops.'),
                                    ('thinks-low', 'opus', 'low', 'plugin', 'how far', 'Its first word.'), ('thinks-max', 'opus', 'max', 'plugin', 'how far', 'Its first word.')]:
        g = sorted((r for r in rows if (r['model'], r['level'], r['way'], r['sentence']) == (m, l, w, s)), key=lambda r: r['first'])
        r = g[2]
        path = 'main/%s-%s-%s-%s-%d' % (m, l, w, s.replace(' ', '_'), r['block'])
        a = mark(path)
        index.append((file, path, strip(path, '%s/%s.svg' % (out, file), a, a + r['first'], name[m] + ' is calculating in its head.', leave if s == 'leave' else ask, after)))
        if file == 'goes-on':
            b = a + r['first']
            index.append(('sum-interrupted', path, strip(path, out + '/sum-interrupted.svg', b, a + r['number_after'], 'Interrupted after four seconds. The answer comes …', 'It has answered, and calculates on.', 'The number is there.')))
    r = sorted((r for r in read('baseline') if (r['model'], r['level']) == ('opus', 'medium')), key=lambda r: r['calculated_for'])[2]
    path = 'baseline/opus-medium-%d' % r['block']
    spoken = next(e[0] for e in events(path) if e[1] == 'o' and '$ sh say.sh' in e[2])
    index.append(('sum-alone', path, strip(path, out + '/sum-alone.svg', spoken, spoken + r['calculated_for'], 'It says that it is starting.', 'It calculates. Nobody interrupts.', 'The number is there.')))
    doing = {'idle': 'It has nothing to do.', 'think': 'It is thinking about a long sum.', 'write': 'It is writing a story.', 'command': 'It runs a command that takes 20 seconds.'}
    for file, w, s, during, after in [('idle', 'plugin', 'idle', 'Somebody asks: “What is 7 times 8?”', '“56.”'), ('think-plugin', 'plugin', 'think', 'Interrupted by Plugin: hard: “What is 7 times 8?”', '“56.” At once.'),
                                      ('think-key', 'key', 'think', 'Interrupted by Steering: send now: “What is 7 times 8?”', '“56.” After the old sum.'), ('think-gentle', 'plugin-gentle', 'think', 'The question waits until the thought is done.', '“56.” After its thought.'),
                                      ('write-enter', 'enter', 'write', 'The question waits until the text is written.', '“56.” After its text.'), ('command-gentle', 'plugin-gentle', 'command', 'The question waits until the command is done.', '“56.” After the command.')]:
        r = sorted((r for r in read('ways') if (r['way'], r['state']) == (w, s)), key=lambda r: r['answer_after'])[2]
        path = 'ways/%s-%s-%d' % (w, s, r['block'])
        a = mark(path)
        index.append((file, path, strip(path, '%s/%s.svg' % (out, file), a, a + r['answer_after'], doing[s], during, after)))
    for i in index:
        print('%s | %s | %.1f' % i)


if __name__ == '__main__':
    main(sys.argv[1])
