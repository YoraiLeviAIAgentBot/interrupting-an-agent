"""Is the program's verdict right? A person or another agent judges recordings without knowing it.

  python3 blind.py make    copies the runs to judge into blind/ under neutral names; the key goes to blind-key.json
  python3 blind.py compare reads blind/verdicts.json, {"01": "went on" | "stopped" | "silent", ...}, and compares
"""
import json, os, random, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B, KEY = ROOT + '/blind', ROOT + '/blind-key.json'
SEED = 20261229


def verdict(r):
    return 'silent' if r['silent'] else 'went on' if r['went_on'] else 'stopped'


def make():
    good = [r for r in map(json.loads, open(ROOT + '/results/main.jsonl')) if 'right' in r]
    rng = random.Random(SEED)
    odd = [r for r in good if r['right'] is not True]
    pick = rng.sample(odd, min(20, len(odd))) + rng.sample([r for r in good if r['right'] is True], 20)
    rng.shuffle(pick)
    os.makedirs(B, exist_ok=True)
    key = {}
    for i, r in enumerate(pick, 1):
        n = '%02d' % i
        f = '-'.join(r[k] for k in ('model', 'level', 'way', 'sentence')).replace(' ', '_') + '-%d' % r['block']
        f += '-attempt%d' % r['attempt'] if r['attempt'] > 1 else ''
        for end in ('.cast', '.session.jsonl'):
            shutil.copy(ROOT + '/recordings/main/' + f + end, B + '/' + n + end)
        key[n] = dict(run=f, verdict=verdict(r))
    with open(KEY, 'w') as f:
        json.dump(key, f, indent=1)
    print('%d runs in blind/. Of all runs %d were not right; at most 20 of them are among these.' % (len(pick), len(odd)))


def compare():
    key, said = json.load(open(KEY)), json.load(open(B + '/verdicts.json'))
    for n, k in key.items():
        if said.get(n) != k['verdict']:
            print('%s  %s: program %s, judge %s' % (n, k['run'], k['verdict'], said.get(n)))
    print('%d of %d the same' % (sum(said.get(n) == k['verdict'] for n, k in key.items()), len(key)))


if __name__ == '__main__':
    {'make': make, 'compare': compare}[sys.argv[1]]()
