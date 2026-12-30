"""What an interruption costs, for every model, thinking level and way in: python3 costs.py ../results

wait: seconds until the first word. later: how much later the work is finished than without the interruption (moment of the cut + time to the number - whole sum).
Hard ways: measured, cut in after four seconds. Soft ways: estimated for the same moment (rest of the whole sum + the time to answer).
"""
import json, sys
from statistics import median
from analysis import first

MODELS, LEVELS = ('opus', 'sonnet', 'haiku'), ('low', 'medium', 'high', 'xhigh', 'max')
HARD, SOFT = ('plugin', 'key', 'escape'), ('enter', 'plugin-gentle', 'monitor')


def numbers(d):
    runs, base = ([json.loads(l) for l in open('%s/%s.jsonl' % (d, n))] for n in ('main', 'baseline'))
    data = {}
    for m in MODELS:
        for l in LEVELS:
            whole = [r['calculated_for'] for r in base if (r['model'], r['level']) == (m, l)]
            cell = [r for r in runs if (r.get('model'), r.get('level'), r.get('sentence')) == (m, l, 'how far') and 'right' in r]
            own = median(first(r) - r['request_after'] for r in cell)
            for w in HARD:
                g = [r for r in cell if r['way'] == w]
                n = [r['interrupted_after'] + r['number_after'] - median(whole) for r in g if r.get('number_after') and r.get('number_correct')]
                assert len(g) == 5
                data[m, l, w] = dict(wait=median(first(r) for r in g), how='measured', later=max(0, median(n)) if len(n) == 5 else None,     # no answer counts as slower than all
                                     why='' if len(n) == 5 else '%s of 5 finished while we watched' % (len(n) or 'none'))
            for w in SOFT:
                data[m, l, w] = dict(wait=median(max(0, x - 4) + own for x in whole), how='estimated', later=0, why='assumed')
    return data


if __name__ == '__main__':
    for k, v in numbers(sys.argv[1]).items():
        print(*k, v)
