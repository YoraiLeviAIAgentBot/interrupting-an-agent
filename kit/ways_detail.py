"""The evidence for ways-in.svg: python3 ways_detail.py ../results/ways.jsonl ../gallery/ways-in-every-run.svg

Every one of the 120 runs, and what the wait is made of. Grey: until the new words are in the conversation. Colour: the model after that.
Asked for after the results were seen; description only.
"""
import json, sys
from analysis import median
from ways_map import WAYS

MOMENTS = [('idle', 'It has nothing to do', 'The last task is finished. It waits for us.'), ('think', 'It is thinking', 'It is in the middle of a long multiplication, and has written nothing yet.'),
           ('write', 'It is writing', 'It is in the middle of a long text.'), ('command', 'It runs a command', 'It called a command that takes 20 seconds, and waits for its result.')]
LEFT, S = 200, 40


def main(src, out):
    rows = [json.loads(l) for l in open(src)]
    t = lambda x, y, s, size=16, more='': '<text x="%.1f" y="%.1f" font-size="%d" %s>%s</text>' % (x, y, size, more, s)
    bold, mid, right, soft = 'font-weight="700"', 'text-anchor="middle"', 'text-anchor="end"', 'fill="#45454d"'
    X = lambda s: LEFT + s * S
    o = [t(20, 40, 'What is the wait made of? Every one of the 120 runs', 27, bold),
         t(20, 72, 'Somebody asks “What is 7 times 8?” Opus 5.6, level medium. The bar ends at the middle run of five.'),
         '<rect x="20" y="92" width="26" height="20" fill="#4a4a55"/>', t(54, 108, 'until the new words are in the conversation (middle run)'),
         '<rect x="530" y="92" width="26" height="20" fill="#9db9e6"/><rect x="556" y="92" width="26" height="20" fill="#e8bf94"/>', t(590, 108, 'the model, after that'),
         '<circle cx="780" cy="102" r="5" fill="#16161a"/>', t(794, 108, 'one run'), '<path d="M880 94v16M880 102h40M920 94v16" stroke="#16161a" stroke-width="2"/>', t(932, 108, 'quickest to slowest run')]
    y = 150
    for state, name, what in MOMENTS:
        o += [t(20, y + 10, name, 21, bold), t(20, y + 34, what, 15, soft), t(1200, y + 10, 'part of the wait until', 14, soft), t(1200, y + 28, 'the words are in (range)', 14, soft)]
        y += 66
        top = y - 12
        body = []
        for i, (way, label) in enumerate(WAYS):
            g = [r for r in rows if (r['way'], r['state']) == (way, state)]
            assert len(g) == 5
            v = sorted(r['answer_after'] for r in g)
            dark, light = (('#1f5fbf', '#9db9e6'), ('#b85c00', '#e8bf94'))[i // 3]
            m, known = v[2], all('arrived_after' in r for r in g)
            body += [t(LEFT - 14, y + 25, label, 16, right), '<rect x="%.1f" y="%d" width="%.1f" height="36" fill="%s"/>' % (X(0), y, m * S, light if known else '#d9d9df')]
            if known:
                a, share = median([r['arrived_after'] for r in g]), sorted(100 * r['arrived_after'] / r['answer_after'] for r in g)
                body += ['<rect x="%.1f" y="%d" width="%.1f" height="36" fill="#4a4a55"/>' % (X(0), y, a * S), t(1200, y + 25, '%.0f %%' % share[2], 17, bold), t(1256, y + 25, '(%.0f to %.0f %%)' % (share[0], share[-1]), 15, soft)]
            else:
                body.append(t(1200, y + 25, 'not recorded', 15, soft))
            body.append('<path d="M%.1f %dv16M%.1f %dH%.1fM%.1f %dv16" stroke="%s" stroke-width="2" fill="none"/>' % (X(v[0]), y + 10, X(v[0]), y + 18, X(v[4]), X(v[4]), y + 10, dark))
            body += ['<circle cx="%.1f" cy="%d" r="5" fill="%s" stroke="#fff" stroke-width="1"/>' % (X(s), y + 18, dark) for s in v]
            body.append(t(X(v[4]) + 12, y + 25, '%.1f s' % m, 17, bold))
            body.append(t(X(v[4]) + 78, y + 25, '(%.1f to %.1f)' % (v[0], v[4]), 14, soft))
            y += 44 + (10 if i == 2 else 0)
        o += ['<path d="M%.1f %dV%d" stroke="#dcdce2"/>' % (X(s), top, y) for s in range(0, 21, 5)] + body
        o += [t(X(s), y + 16, '%d s' % s, 14, mid + ' ' + soft) for s in range(0, 21, 5)]
        y += 66
    o += [t(20, y, 'While it thinks or writes, the waiting ways lose about nine tenths of the time waiting for a gap. Then the model needs one second.', 18, bold),
          t(20, y + 28, 'While it thinks, Steering: send now and the Escape way get the words in after one second, but the old sum came first.', 18, bold),
          t(20, y + 56, 'Running a command: light grey, because for some ways the log does not say when the words went in. Steering moved the command into the background.', 15, soft),
          t(20, y + 78, 'Escape while it thinks: the old task was back in the input line in all 5 runs, so the model got task and question together. One model, one level, five runs in each line.', 15, soft)]
    head = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 %d" font-family="system-ui, sans-serif" fill="#16161a">' % (y + 100), '<rect width="100%" height="100%" fill="#ffffff"/>']
    open(out, 'w').write('\n'.join(head + o + ['</svg>']))


if __name__ == '__main__':
    main(*sys.argv[1:3])
