"""Seen after the runs: is the usual time right?   python3 second_usual.py ../results/main-round.jsonl ../results/undisturbed.jsonl      (needs numpy)

A run that nobody stops (soft ways, and the 15 mixed in without an interruption) shows the usual time a second time. Here: how it compares with the usual time that was fixed
before the big round, and what "finished later after a stop" would be if both were taken together. Shown beside the planned numbers, never instead of them.
"""
import collections, json, math, sys
from statistics import median
from plan_main import usual

HARD, LEVELS = ('plugin', 'key', 'escape'), ('low', 'medium', 'high', 'xhigh', 'max')


def main(source, undisturbed):
    before = usual(undisturbed)
    runs = [r for r in map(json.loads, open(source)) if r.get('used') and r.get('right') and r.get('number_at')]
    calm = [r for r in runs if r.get('way') not in HARD]
    cells = collections.defaultdict(list)
    for r in map(json.loads, open(undisturbed)):
        if r.get('right'):
            cells[r['model'], r['level'], r['task']].append(math.log(r['number_at']))
    for r in calm:
        cells[r['model'], r['level'], r['task']].append(math.log(r['number_at']))
    both = {k: math.exp(sum(v) / len(v)) for k, v in cells.items()}
    print('model level | runs nobody stopped, middle, as a share of the usual time | after a stop, finished later: planned way, with both together (middle run, all moments)')
    for m in ('opus', 'sonnet', 'haiku'):
        for l in LEVELS:
            c = [r['number_at'] / before[m, l, r['task']] for r in calm if (r['model'], r['level']) == (m, l)]
            h = [r for r in runs if (r['model'], r['level']) == (m, l) and r.get('way') in HARD and r['state'] == 'counts']
            late = lambda u: median(r['number_at'] - u[m, l, r['task']] for r in h)
            print('%-7s%-7s %2d runs  %.2f   | %2d runs  %5.1f s  %5.1f s' % (m, l, len(c), median(c), len(h), late(before), late(both)))


if __name__ == '__main__':
    main(*sys.argv[1:])
