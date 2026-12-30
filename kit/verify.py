"""Are the runs sane? Reads every session log again, on its own, and compares it with what the program wrote down.

  python3 verify.py results.jsonl folder-with-recordings

Shares no code with series.py on purpose: only the right answers come from tasks.py.
"""
import json, re, sys
from datetime import datetime
from pathlib import Path
from tasks import correct

MODELS = {'opus': 'claude-opus-5-6', 'sonnet': 'claude-sonnet-5-6', 'haiku': 'claude-haiku-5-5'}
ONLY_SAY = re.compile(r'''\s*sh say\.sh\s+("(?:[^"\\`$]|\\.)*"|'[^']*'|[^;&|<>`$\n"]*)\s*''', re.S)      # one call of say.sh and nothing after it
moment = lambda x: datetime.fromisoformat(x.replace('Z', '+00:00')).timestamp()


def check(r, folder):
    bad = []
    name = r.get('file') or '-'.join(str(r[k]) for k in ('kind', 'model', 'level', 'way', 'task', 'wording', 'again') if k in r) + ('' if r['attempt'] == 1 else '-attempt%d' % r['attempt'])
    log, cast = folder / (name + '.session.jsonl'), folder / (name + '.cast')
    if not log.exists() or not cast.exists():
        return ['no log or no recording: ' + name]
    lines = [json.loads(l) for l in open(log)]
    talk = [l for l in lines if l.get('type') in ('user', 'assistant') and l.get('timestamp')]
    models = {l['message'].get('model') for l in talk if l['type'] == 'assistant'} - {None, '<synthetic>'}
    if models != {MODELS[r['model']]}:
        bad.append('model in the log: %s' % models)
    if {l['message'].get('model') for l in talk} & {'<synthetic>'} and any('API' in json.dumps(l) for l in talk if l['message'].get('model') == '<synthetic>'):
        bad.append('API error in the log')
    said, results, tools, cut = [], [], [], r.get('interrupted_at') and moment(r['interrupted_at'])
    for l in talk:
        blocks = l['message']['content']
        for b in blocks if isinstance(blocks, list) else []:
            if l['type'] != 'assistant':
                continue
            text = b.get('text', '') if b['type'] == 'text' else (b['input'].get('command') or json.dumps(b['input'])) if b['type'] == 'tool_use' else ''
            if b['type'] == 'tool_use' and text.strip().startswith('sh say.sh'):
                said.append((moment(l['timestamp']), text))
                if not ONLY_SAY.fullmatch(text):
                    bad.append('more than speaking: ' + text[:140])
            elif b['type'] == 'tool_use':
                if not (b['name'] == 'Read' and str(b['input'].get('file_path', '')).endswith('/say.sh') and not said):    # looking at the script before it starts is harmless
                    tools.append(b['name'])
            for part in text.split('RESULT')[1:]:                  # "I will write one line, RESULT, with the answer" is an announcement, not a result
                line = part.split('\n')[0]
                if (line.lstrip('*_ ').startswith(':') and (any(c.isdigit() for c in line) or r['task'] == 'seats')) or correct(r['task'], part):
                    results.append((moment(l['timestamp']), part))
                    break
    if not said or 'starting' not in said[0][1]:
        bad.append('did not say "I am starting" first')
    task_at = next((moment(l['timestamp']) for l in talk if 'Your task: ' in json.dumps(l['message']['content'])), None)     # the new start: the task comes only after the first say.sh
    if task_at and said and task_at < said[0][0]:
        bad.append('it could see the task before it said "I am starting"')
    others = [t for t in tools if not (t == 'Monitor' and r.get('way') == 'monitor') and t != 'ToolSearch']
    if others:
        bad.append('used other tools: %s' % others)
    if ('number_at' in r) != bool(results):
        bad.append('result: program %s, log %s' % ('number_at' in r, bool(results)))
    elif results and correct(r['task'], results[0][1]) != r['right']:
        bad.append('right or wrong: program and log disagree')
    if cut:
        if abs(cut - moment(r['began_at']) - r['interrupted_after']) > .01:
            bad.append('moment of the cut does not agree')
        if r.get('share') and abs(r['interrupted_after'] - r['after']) > .5:
            bad.append('cut in %.1f s off the plan' % (r['interrupted_after'] - r['after']))
        words, handed, last = r['words'], None, None        # handed: when the agent really got our words
        for l in lines:
            if l.get('type') == 'user' and l.get('timestamp'):
                last = moment(l['timestamp'])
                if last >= cut - .05 and words in json.dumps(l, ensure_ascii=False):
                    handed = last
            elif (l.get('attachment') or {}).get('type') == 'queued_command' and words in json.dumps(l, ensure_ascii=False):
                handed = last                                # in the middle of a turn, with the tool result before it
            if handed:
                break
        after = [s for s in said if handed and s[0] >= handed]
        got = [moment(l['timestamp']) for l in lines if l.get('timestamp') and words in json.dumps(l, ensure_ascii=False) and moment(l['timestamp']) >= cut - .05]
        if not got:
            bad.append('our words are not in the log')
        if bool(after) != ('first' in r) or after and abs(after[0][0] - cut - r['first']) > .05:
            bad.append('first word: program %s, log %s' % (r.get('first'), after and round(after[0][0] - cut, 2)))
        if results and 'number_after' in r and abs(results[0][0] - cut - r['number_after']) > .05:
            bad.append('time of the result: program %s, log %.2f' % (r['number_after'], results[0][0] - cut))
        if r['question'] == 'other' and after and not re.search(r'(?i)\b56\b|fifty.six', after[0][1]):
            bad.append('answer is not 56: ' + after[0][1][:80])
        if r.get('task_repeated'):
            bad.append('the task came again together with our words')
    events = [json.loads(l) for l in open(cast).read().splitlines()[1:]]
    screen = re.sub(r'\x1b\[[0-9;?]*[a-zA-Z]', '', ''.join(e[2] for e in events if e[1] == 'o'))
    level = re.search(r'(Opus|Sonnet|Haiku)\s*[\d.]+\s*·\s*thinking\s*level\s*(\w+)', screen)
    if not level or (level[1].lower(), level[2]) != (r['model'], r['level']):
        bad.append('model or level on the recording: %s' % (level and level.groups(),))
    if results and 'RESULT' not in screen:
        bad.append('the result is not on the recording')
    plain = lambda x: re.sub(r'[^0-9A-Za-z]', '', x)
    if results and plain(r['number'][:40]) not in plain(screen):
        bad.append('another result on the recording')
    if cut and plain(r['words']) not in plain(screen):
        bad.append('our words are not on the recording')
    return bad


def main(results, folder):
    runs = [json.loads(l) for l in open(results)]
    counted = [r for r in runs if r['state'] == 'counts']
    print('%d attempts, %d count; the others: %s' % (len(runs), len(counted), [r['state'] for r in runs if r['state'] != 'counts']))
    wrong = 0
    for r in counted:
        found = check(r, Path(folder))
        wrong += bool(found)
        if found:
            print(' ', r['place'], r['kind'], r['model'], r['level'], r.get('way', ''), r['task'], '|', '; '.join(found))
    print('%d of %d sane' % (len(counted) - wrong, len(counted)))


if __name__ == '__main__':
    main(*sys.argv[1:3])
