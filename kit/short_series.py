"""Tables of the two short series, and the check whether an interrupted agent started its sum again.

  python3 short_series.py ../results
"""
import collections, json, sys
from analysis import LEVELS, MODELS, NEVER, median, median_interval

STATES = ['idle', 'think', 'call', 'talk']


def load(path):
    return [json.loads(l) for l in open(path)]


def main(d):
    ways, base = load(d + '/ways.jsonl'), load(d + '/baseline.jsonl')
    good = [r for r in ways if r.get('counts')]
    states = sorted({r['state'] for r in ways}, key=lambda s: STATES.index(s) if s in STATES else 9)
    print('### Every way in\n\n%d runs made, %d count. Median seconds until the answer (fastest to slowest), 5 runs each.\n' % (len(ways), len(good)))
    print('| Way in | %s |\n|---|%s' % (' | '.join(states), '---|' * len(states)))
    for w in dict.fromkeys(r['way'] for r in sorted(ways, key=lambda r: ['key', 'escape', 'plugin', 'plugin-gentle', 'enter', 'monitor'].index(r['way']))):
        c = []
        for s in states:
            v = [r.get('answer_after', NEVER) for r in good if (r['way'], r['state']) == (w, s)]
            c.append('–' if not v else '%.1f (%.1f to %.1f), n=%d' % (median(v), min(v), max(v), len(v)) if NEVER not in v else '%d of %d without answer' % (v.count(NEVER), len(v)))
        print('| %s | %s |' % (w, ' | '.join(c)))
    print('\nTask repeated after the interruption: ', dict(collections.Counter((r['way'], r['state']) for r in good if r.get('task_repeated'))) or 'none')
    print('\n### The same sum without an interruption\n\n| Model | Level | Runs | Right | Seconds calculated (median) | fastest to slowest |\n|---|---|---|---|---|---|')
    for m in MODELS:
        for l in LEVELS:
            g = [r for r in base if (r['model'], r['level']) == (m, l)]
            v = [r.get('calculated_for', NEVER) for r in g]
            print('| %s | %s | %d | %d | %.1f | %.1f to %.1f |' % (m, l, len(g), sum(bool(r.get('number_correct')) for r in g), median(v), min(v), max(v)))


if __name__ == '__main__':
    main(sys.argv[1])
