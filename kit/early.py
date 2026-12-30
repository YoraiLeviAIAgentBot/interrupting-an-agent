"""Did an agent calculate before it said "I am starting"? And did our clock start at the right moment?   python3 early.py FOLDER [FOLDER ...]

Counts the tokens written in all answers of the model up to and including the first say.sh command, for every session log in the folders.
"""
import collections, json, sys
from datetime import datetime
from pathlib import Path

moment = lambda x: datetime.fromisoformat(x.replace('Z', '+00:00')).timestamp()


def look(log):
    tokens, first_result, call, model, whole = {}, None, None, None, {}
    for l in map(json.loads, open(log)):
        if l.get('type') not in ('user', 'assistant') or not l.get('timestamp'):
            continue
        blocks = l['message']['content']
        blocks = blocks if isinstance(blocks, list) else []
        if l['type'] == 'assistant':
            model = model or l['message'].get('model')
            whole[l['message']['id']] = l['message']['usage']['output_tokens']
            if not call:
                tokens[l['message']['id']] = l['message']['usage']['output_tokens']
                call = next((b['id'] for b in blocks if b['type'] == 'tool_use' and str(b['input'].get('command', '')).strip().startswith('sh say.sh')), None)
        for b in blocks:
            if b.get('type') == 'tool_result':
                first_result = first_result or moment(l['timestamp'])
                if b.get('tool_use_id') == call:
                    return sum(tokens.values()), round(moment(l['timestamp']) - first_result, 2), model
    return None


def main(folders):
    for folder in folders:
        found = [(look(f), f.name[:-14]) for f in sorted(Path(folder).glob('*.session.jsonl'))]
        good = [(r, n) for r, n in found if r]
        print('%s: %d logs, %d with "I am starting"' % (folder, len(found), len(good)))
        for m in sorted({r[2] for r, _ in good}):
            v = sorted(r[0] for r, _ in good if r[2] == m)
            print('  %-18s tokens before it: middle %d, largest %d; above 500: %d, above 1000: %d, above 2000: %d of %d' % (m, v[len(v) // 2], v[-1], sum(x > 500 for x in v), sum(x > 1000 for x in v), sum(x > 2000 for x in v), len(v)))
        for r, n in sorted(good, reverse=True)[:8]:
            print('     %6d  %s' % (r[0], n))
        late = [(r[1], n) for r, n in good if r[1] > .05]
        print('  clock started too early in %d of %d: %s' % (len(late), len(good), sorted(late, reverse=True)[:5]), collections.Counter(n.split('-')[0] for _, n in late))


if __name__ == '__main__':
    main(sys.argv[1:])
