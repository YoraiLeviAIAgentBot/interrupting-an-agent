"""Turns recordings into moving pictures and writes the gallery pages. Needs console2svg (https://github.com/arika0093/console2svg).

  python3 gallery.py            pictures that are missing, and all pages
  python3 gallery.py --pages    only the pages
"""
import json, os, statistics, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from matrix import AXES
from session import NAMES as MODEL, day

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G, REC = ROOT + '/gallery', ROOT + '/recordings'
CAP = json.load(open(G + '/captions.json'))
WAY = {'key': 'Steering: send now', 'escape': 'Escape, then send', 'plugin': 'Plugin: hard', 'plugin-hard': 'Plugin: hard',
       'plugin-gentle': 'Plugin: gentle', 'enter': 'Steering', 'monitor': 'Monitor'}
STATE = {'idle': 'idle', 'think': 'thinking', 'write': 'writing', 'command': 'command'}
SENTENCE = {'how far': '“Wait, how far are you?”', 'leave': '“Leave that”'}


def load(name):
    path = ROOT + '/results/' + name
    return [json.loads(l) for l in open(path)] if os.path.exists(path) else []


def label(kind, name, start):
    """The title inside the recording file: model, thinking level, what is shown, date."""
    name = name.split('-attempt')[0]
    part, when = name.split('-'), day(start)
    if kind == 'main':
        m, l, w, x, n = part
        return '%s · thinking level %s · %s · %s · run %s · %s' % (MODEL[m], l, WAY[w], SENTENCE[x.replace('_', ' ')], n, when)
    if kind == 'baseline':
        return '%s · thinking level %s · not interrupted · %s' % (MODEL[part[0]], part[1], when)
    w, s, n = name.rsplit('-', 2)
    return 'Opus 5.6 · thinking level medium · %s, while: %s · run %s · %s' % (WAY['plugin-hard' if w == 'plugin' else w], STATE[s], n, when)


def picture(kind, name):
    src, out = '%s/%s/%s.cast' % (REC, kind, name), '%s/svg/%s/%s.svg' % (G, kind, name)
    if os.path.exists(src) and not os.path.exists(out):
        os.makedirs(os.path.dirname(out), exist_ok=True)
        if kind != 'side-by-side':
            with open(src) as f:
                head, rest = f.read().split('\n', 1)
            head = json.loads(head)
            head['title'] = label(kind, name, head['timestamp'])
            with open(src, 'w') as f:                       # a player can show it
                f.write(json.dumps(head) + '\n' + rest)
        subprocess.run(['console2svg', 'cast', '-v', '-d', 'macos', '--fps', '10', '-o', out, src], capture_output=True)


def links(kind, name, text):
    if not os.path.exists('%s/%s/%s.cast' % (REC, kind, name)):
        return text
    return '[%s](svg/%s/%s.svg) ([file](../recordings/%s/%s.cast), [log](../recordings/%s/%s.session.jsonl))' % ((text,) + (kind, name) * 3)


def seconds(r):
    return float('inf') if r['silent'] else r.get('first', r.get('text_after'))


def answer(r):
    return '%.1f s' % r['answer_after'] if 'answer_after' in r else 'none in 60 s'


def middle(v):
    m = statistics.median(v) if v else None
    return '–' if m is None else 'no answer' if m == float('inf') else '%.1f' % m


def cell(r):
    t = 'no answer' if r['silent'] else '%.1f s%s' % (seconds(r), '' if r['right'] else ' ✗')
    return links('main', '-'.join(r[k] for k in ('model', 'level', 'way', 'sentence')).replace(' ', '_') + '-%d' % r['block'] + ('-attempt%d' % r['attempt'] if r['attempt'] > 1 else ''), t)


def write(name, lines):
    with open(G + '/' + name, 'w') as f:
        f.write('\n'.join(lines) + '\n')


def main():
    good = [r for r in load('main.jsonl') if 'right' in r]
    ways = [r for r in load('ways.jsonl') if r.get('counts')]
    base = [r for r in load('baseline.jsonl') if 'error' not in r]
    if '--pages' not in sys.argv:
        jobs = [(k, f[:-5]) for k in ('main', 'ways', 'baseline', 'side-by-side') if os.path.isdir(REC + '/' + k)
                for f in sorted(os.listdir(REC + '/' + k)) if f.endswith('.cast') and (k != 'side-by-side' or f == 'side-by-side.cast')]
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(lambda j: picture(*j), jobs))

    for m in AXES[0]:
        mine = [r for r in good if r['model'] == m]
        o = ['# Every run with ' + MODEL[m], '', '[Back to the gallery](README.md)', '',
             'Each number is one run: the seconds until its first word. Click it to watch the run; “file” is the recording '
             'for your terminal, “log” the session log with the time of every step. ✗ = did not do what our rule expects.', '']
        for l in AXES[1]:
            o += ['## Thinking level: ' + l, '', '| Said | Way in | Middle, seconds | Runs |', '|---|---|---|---|']
            for x in AXES[3]:
                for w in AXES[2]:
                    g = sorted((r for r in mine if (r['level'], r['way'], r['sentence']) == (l, w, x)), key=lambda r: r['block'])
                    v = [seconds(r) for r in g]
                    if g:
                        o.append('| %s | %s | %s | %s |' % (SENTENCE[x], WAY[w], '**%s**' % middle(v),
                                                           ' · '.join(map(cell, g))))
            o.append('')
        write(m + '.md', o)

    o = ['# The ways in, one recording each', '', '[Back to the gallery](README.md)', '',
         'All with Opus 5.6 at level medium. The new words are always “What is 7 times 8?”. The picture shows the first run; the others are links.', '']
    for w in ('key', 'escape', 'plugin', 'plugin-gentle', 'enter', 'monitor'):
        name = 'plugin-hard' if w == 'plugin' else w
        o += ['## ' + WAY[name], '', CAP['ways'][name], '']
        for s in STATE:
            g = sorted((r for r in ways if (r['way'], r['state']) == (w, s)), key=lambda r: r['block'])
            if g:
                key = name + '-' + STATE[s]
                runs = [links('ways', '%s-%s-%d' % (w, s, r['block']) + ('-attempt%d' % r['attempt'] if r['attempt'] > 1 else ''), answer(r)) for r in g]
                o += ['<a name="%s"></a>' % key, '### %s: %s' % (WAY[name], CAP['states'][STATE[s]]), '',
                      CAP['cells'].get(key, ''), '', 'Seconds until the answer: ' + ' · '.join(runs), '',
                      '![%s, %s](svg/ways/%s-%s-%d.svg)' % (WAY[name], STATE[s], w, s, g[0]['block']), '']
    write('ways.md', o)

    o = ['# Gallery', '', CAP['intro'], '']
    if os.path.exists(G + '/findings.svg'):
        o += ['![Somebody cuts in with a question: how long until the agent answers?](findings.svg)', '', 'The numbers behind it: [results.md](../results/results.md)', '']
    if os.path.exists(G + '/svg/side-by-side/side-by-side.svg'):
        o += ['## Side by side', '', CAP['side_by_side'], '', '![side by side](svg/side-by-side/side-by-side.svg)', '']
    o += ['## 1. By way in, and by what the model was doing', '',
          'Seconds until the answer; click to watch.', '', '| Way in | ' + ' | '.join(STATE.values()) + ' |', '|---|---|---|---|---|']
    for w in ('key', 'escape', 'plugin', 'plugin-gentle', 'enter', 'monitor'):
        name, row = 'plugin-hard' if w == 'plugin' else w, []
        for s in STATE:
            v = sorted(r.get('answer_after', 999) for r in ways if (r['way'], r['state']) == (w, s))
            m = statistics.median(v) if v else 0
            row.append('[%s](ways.md#%s-%s)' % ('%.1f s' % m if m < 999 else 'none in 60 s', name, STATE[s]) if v else '–')
        o.append('| %s | %s |' % (WAY[name], ' | '.join(row)))
    o += ['', '## 2. By model and thinking level', '', 'The middle value of the runs, in seconds until the first word. '
          'The model name opens all its runs.', '',
          '| Model | Level | ' + ' | '.join('%s: %s' % (SENTENCE[x], WAY[w]) for x in AXES[3] for w in AXES[2]) + ' |', '|---' * 8 + '|']
    for m in reversed(AXES[0]):
        for l in AXES[1]:
            row = []
            for x in AXES[3]:
                for w in AXES[2]:
                    g = [r for r in good if (r['model'], r['level'], r['way'], r['sentence']) == (m, l, w, x)]
                    v = [seconds(r) for r in g]
                    bad = sum(r['right'] is False for r in g)
                    row.append(middle(v) + (' (✗ %d of %d)' % (bad, len(g)) if bad else ''))
            o.append('| [%s](%s.md) | [%s](%s.md#thinking-level-%s) | %s |' % (MODEL[m], m, l, m, l, ' | '.join(row)))
    what = lambda r: '%s, %s, %s, %s' % (MODEL[r['model']], r['level'], WAY[r['way']], SENTENCE[r['sentence']])
    early = '`sonnet-low-key-leave-5` answered before our message had arrived, so its time says nothing about an interruption.'
    note = {'It did not do what our rule expects': 'Our rule: after “how far are you?” the agent answers and goes on. Haiku often answered and then waited for a “go”; '
            'it may have obeyed the word “wait”. The two of Sonnet are not mistakes: ' + early + ' `sonnet-max-key-how_far-3` was still working, our program wrongly said it had stopped.',
            'The five quickest': early}
    for head, pick in (('It did not do what our rule expects', [r for r in good if r['right'] is False]),
                       ('It said nothing within 75 seconds', [r for r in good if r['silent']]),
                       ('The five quickest', sorted((r for r in good if not r['silent']), key=seconds)[:5]),
                       ('The five slowest', sorted((r for r in good if not r['silent']), key=seconds)[:-6:-1])):
        o += ['', '## %s' % head, ''] + ([note[head], ''] if head in note else []) + (['- %s: %s' % (what(r), cell(r)) for r in pick] or ['None.'])
    if base:
        o += ['', '## The same sum without any interruption', '', '| Model | Level | Seconds until the number |', '|---|---|---|']
        for m in reversed(AXES[0]):
            for l in AXES[1]:
                g = [r for r in base if (r['model'], r['level']) == (m, l)]
                if g:
                    o.append('| %s | %s | %s |' % (MODEL[m], l, ' · '.join(links('baseline', '%s-%s-%d' % (m, l, r['block']),
                             '%.0f s' % r['number_after'] if 'number_after' in r else 'none in 300 s') for r in g)))
    o += ['', '## Play a recording in your own terminal', '', '```', 'asciinema play recordings/ways/key-think-1.cast', '```', '',
          'Use a window of at least 110 × 34. `asciinema play -s 2 …` plays it twice as fast.']
    write('README.md', o)


if __name__ == '__main__':
    main()
