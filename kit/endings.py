"""How did the runs end? A line can only be drawn through runs that finished, so this stands beside every verdict.   python3 endings.py ../results/main-round.jsonl [endings.json]

A wrong result can mean two things: it calculated wrongly, or it only answered our question and stopped ("RESULT: 56"). No program decides that: the few wrong ones are read,
and what was found stands in ../results/read-by-hand.json.
"""
import collections, json, os, sys

READ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../results/read-by-hand.json')
READ = json.load(open(READ)) if os.path.exists(READ) else {}
WAYS = ('plugin', 'key', 'escape', 'enter', 'plugin-gentle', 'monitor')

NAMES = ('finished, right', 'finished, wrong', 'gave the task up', 'still calculating at our limit', 'finished before we cut in', 'never spoke an answer')


def ending(r):
    if r['state'] == 'finished before':
        return NAMES[4]
    if 'number_at' in r and READ.get(r['file']) != 'stopped after our question':
        return NAMES[0] if r['right'] else NAMES[1]
    if 'number_at' in r:
        return NAMES[2]
    return NAMES[2] if r['end'] == 'gave up' else NAMES[3]


def main(source, out=None):
    table = collections.defaultdict(collections.Counter)
    for r in map(json.loads, open(source)):
        if r['kind'] == 'main' and r.get('used', True):
            k = r['model'] + (' stop it' if r['way'] in ('plugin', 'key', 'escape') else ' let it finish')
            for k2 in (k, r['model'] + ' ' + r['way']):
                table[k2]['runs'] += 1
                table[k2][ending(r)] += 1
            if r['state'] == 'counts' and 'first' not in r:      # not an ending of its own: it may have finished all the same
                for k2 in (k, r['model'] + ' ' + r['way']):
                    table[k2][NAMES[5]] += 1
    for m in ('opus', 'sonnet', 'haiku'):
        for h in (' stop it', ' let it finish'):
            c = table[m + h]
            print('%-22s %3d runs: ' % (m + h, c['runs']) + ', '.join('%d %s' % (c[n], n) for n in NAMES if c[n]))
    print('\nstopped after our question and never went back to the task, of the runs that we interrupted')
    for m in ('opus', 'sonnet', 'haiku'):
        print('  %-7s' % m, ', '.join('%s %d of %d' % (w, table[m + ' ' + w][NAMES[2]], table[m + ' ' + w]['runs'] - table[m + ' ' + w][NAMES[4]]) for w in WAYS))
    print('\nwrong results that nobody has read yet:', [r['file'] + ' | ' + r['number'][:70] for r in map(json.loads, open(source)) if r['kind'] == 'main' and r.get('used', True) and 'number' in r and not r['right'] and r['file'] not in READ])
    if out:
        json.dump(table, open(out, 'w'), indent=1)


if __name__ == '__main__':
    main(*sys.argv[1:])
