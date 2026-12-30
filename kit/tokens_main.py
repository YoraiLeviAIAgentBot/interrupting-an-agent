"""Question A a second time, with tokens instead of seconds: how much does the agent write after the cut, compared with a whole task? Written before the big round was looked at.   (needs numpy)

  python3 tokens_main.py ../results/main-round.jsonl FOLDER-OF-ITS-LOGS ../results/undisturbed.jsonl FOLDER-OF-ITS-LOGS

Tokens don't depend on how busy the service is. Counted: every message of the model that ends after the cut. Same line, same borders as compare_main.py.
"""
import json, math, sys
from datetime import datetime
from compare_main import MODELS, slope, verdict

moment = lambda x: datetime.fromisoformat(x.replace('Z', '+00:00')).timestamp()


def written(log, since):
    each = {}
    for line in open(log):
        r = json.loads(line)
        if r.get('type') == 'assistant' and moment(r['timestamp']) > since:
            each[r['message']['id']] = r['message']['usage']['output_tokens']
    return sum(each.values())


def main(main_round, logs, undisturbed, logs_alone):
    whole = {}
    for r in map(json.loads, open(undisturbed)):
        if r.get('right'):
            whole.setdefault((r['model'], r['level'], r['task']), []).append(math.log(written('%s/alone-%s-%s-%s-%d.session.jsonl' % (logs_alone, r['model'], r['level'], r['task'], r['again']), moment(r['began_at']))))
    whole = {k: math.exp(sum(v) / len(v)) for k, v in whole.items()}
    runs = []
    for r in map(json.loads, open(main_round)):
        if r['kind'] == 'main' and r.get('used', True) and r['state'] == 'counts' and r.get('right') and r.get('number_after'):
            name = r['file'] + ('' if r['attempt'] == 1 else '-attempt%d' % r['attempt'])
            runs.append(dict(model=r['model'], level=r['level'], task=r['task'], way=r['way'], hard=r['way'] in ('plugin', 'key', 'escape'), text=r['text'], question=int(r['question'] == 'other'),
                             moment=r['interrupted_after'] / r['usual'], rest=written('%s/%s.session.jsonl' % (logs, name), moment(r['interrupted_at'])) / whole[r['model'], r['level'], r['task']]))
    for m in MODELS:
        g = [r for r in runs if r['hard'] and r['model'] == m]
        if len(g) < 30:
            print(m, len(g), 'runs so far: too few'); continue
        b, low, high = slope(g)
        rest = sorted(r['rest'] for r in g)
        print(m, len(g), 'tokens after the cut: slope %.2f (%.2f to %.2f) %s; middle run wrote %.2f of a whole task' % (b, low, high, verdict(low, high)[0], rest[len(rest) // 2]))


if __name__ == '__main__':
    main(*sys.argv[1:])
