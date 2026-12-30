"""Puts the parts of the big round together, and says what still has to run.   python3 merge_main.py jobs-main.json main-round.jsonl still.json PART.jsonl [PART.jsonl ...]

A run counts if the program measured it properly, whatever the agent did. Technical failures of ours are run again; all attempts stay in the file, with "state" telling why:
  cut at the wrong moment   more than half a second off the plan
  ended too early           the program took an announcement ("one line, RESULT, with the answer") for the result and stopped watching
For every job the first run that counts is taken: used = true.
"""
import collections, json, re, sys
from tasks import correct

KEYS = ('kind', 'model', 'level', 'way', 'task', 'share', 'text', 'question', 'wording', 'again')
key = lambda r: tuple(r.get(k) for k in KEYS)


def main(jobs, out, still, *parts):
    jobs, runs, done = json.load(open(jobs)), [], set()
    wanted = {key(j) for j in jobs}
    assert len(wanted) == len(jobs)
    for part in parts:
        for r in map(json.loads, open(part)):
            assert key(r) in wanted, r['file']
            r['part'] = part.split('/')[-1][:-6]
            if 'number' in r:                                     # judged again: an earlier program looked only at the first numbers of the line
                r['right'] = correct(r['task'], r['number'])
            if r['state'] in ('counts', 'finished before'):
                if r.get('share') and 'interrupted_after' in r and abs(r['interrupted_after'] - r['after']) > .5:
                    r['state'] = 'cut at the wrong moment'
                elif r['state'] == 'finished before' and r['number_at'] > r['after'] + .5:      # it should have been interrupted long before
                    r['state'] = 'cut at the wrong moment'
                elif r.get('number_at') and not r['right'] and not re.search(r'\d', r['number'].split('\n')[0]):
                    r['state'] = 'ended too early'
                elif r.get('way') in ('plugin', 'key', 'escape') and r.get('right') and r.get('number_after') and r['number_after'] < (r.get('arrived_after') or 0):
                    r['state'], r['why'] = 'finished before', 'finished between the cut and the stop'      # plan-doe.md, "Runs that don't fit"; forgotten here until the big round was compared
            r['used'] = r['state'] in ('counts', 'finished before') and key(r) not in done
            done.add(key(r)) if r['used'] else None
            runs.append(r)
    with open(out, 'w') as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + '\n' for r in runs)
    left = [j for j in jobs if key(j) not in done]
    json.dump(left, open(still, 'w'), indent=0)
    print(len(runs), 'attempts,', len(done), 'jobs done,', len(left), 'still to run;', dict(collections.Counter(r['state'] for r in runs)))
    for r in runs:
        if not r['used']:
            print('  not used:', r['file'], '|', r['state'], '|', r.get('error', '')[:80])


if __name__ == '__main__':
    main(*sys.argv[1:])
