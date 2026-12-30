"""Mends the start of the clock in results of series.py, from the session logs: python3 clock.py small.jsonl folder-with-recordings small-mended.jsonl

The first version of series.py took the first tool result of any kind as "it has said: I am starting". Some agents read say.sh before they run it,
so there the clock began one to two seconds too early. Here it begins at the result of the first say.sh command. The seconds counted from the
interruption do not change. Both starts stay in the file. Also noted: whether our task or words came as pasted content (Claude Code decides that).
"""
import json, sys
from datetime import datetime, timezone
from pathlib import Path
from verify import moment


def main(source, folder, out):
    moved = []
    with open(out, 'w') as f:
        for r in map(json.loads, open(source)):
            name = r.get('file') or '-'.join(str(r[k]) for k in ('kind', 'model', 'level', 'way', 'task', 'wording', 'again') if k in r) + ('' if r['attempt'] == 1 else '-attempt%d' % r['attempt'])
            log = Path(folder) / (name + '.session.jsonl')
            if 'began_at' in r and log.exists():
                lines, call, begun = [json.loads(l) for l in open(log)], None, None
                for l in (x for x in lines if x.get('type') in ('user', 'assistant') and x.get('timestamp')):
                    blocks = (l.get('message') or {}).get('content')
                    for b in blocks if isinstance(blocks, list) else []:
                        if not call and b.get('type') == 'tool_use' and str(b['input'].get('command', '')).strip().startswith('sh say.sh'):
                            call = b['id']
                        if call and not begun and b.get('type') == 'tool_result' and b.get('tool_use_id') == call:
                            begun = moment(l['timestamp'])
                late = round(begun - moment(r['began_at']), 3)
                r['began_too_early'], r['began_at'] = late, datetime.fromtimestamp(begun, timezone.utc).isoformat(timespec='milliseconds').replace('+00:00', 'Z')
                for k in ('interrupted_after', 'number_at', 'calculated_for'):
                    if k in r:
                        r[k] = round(r[k] - late, 3)
                r['pasted'] = any('<pasted_content' in json.dumps(l) for l in lines if l.get('type') == 'user')
                if abs(late) > .05:
                    moved.append((name, late))
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    print('%d clocks moved:' % len(moved), moved)


if __name__ == '__main__':
    main(*sys.argv[1:4])
