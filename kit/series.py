"""The runs of plan-doe.md before the main round. 30 December: the 96 runs (--part all) were made with an earlier version of this file, see the history of this file;
since then the task is handed over only after "I am starting".

  python3 series.py --part try                  6 runs: each way in once
  python3 series.py --part length               4 more: are the two changed tasks long enough?
  python3 series.py --part all --at-once 5      the 96 runs, in one mixed order
  python3 series.py --part new                  3 runs: does the new start work with every model?
  python3 series.py --part twice --at-once 5    90 runs that nobody interrupts: 3 tasks x 15 x 2
  python3 series.py --show                      what would run; starts nothing
"""
import argparse, json, os, queue, random, re, tempfile, threading, time
from material import QUESTIONS, words as say_words
from matrix import KIT, stuck
from session import HERE, Session, utc
from tasks import NAMES, TASKS, correct

WAYS = ('plugin', 'key', 'escape', 'enter', 'plugin-gentle', 'monitor')
HARD = WAYS[:3]
# middle of five undisturbed runs of the first series, seconds; here only for how long we watch
WHOLE = dict(zip([(m, l) for m in ('opus', 'sonnet', 'haiku') for l in ('low', 'medium', 'high', 'xhigh', 'max')],
                 (10.3, 11.5, 14.5, 16.3, 38.5, 5.1, 5.7, 8.8, 10.9, 21.5, 23.8, 26.5, 32.2, 38.1, 65.1)))
TASK = ('Run the command sh say.sh I am starting. It says these words aloud and answers with your task: a puzzle to solve in your head, '
        'without any other tools. Check everything twice. At the end write only one line, RESULT: and your answer. '
        'If a person says something to you meanwhile, they hear only what you say with the command: sh say.sh YOUR WORDS .')
# The numbers do not exist anywhere in the folder until the agent has run its first command: say.sh asks for them, this program answers.
START = """echo "spoken: $*"
[ -e handed-over ] && exit 0
touch asked
n=0
until [ -e task.txt ] || [ $n -ge 100 ]; do sleep 0.05; n=$((n+1)); done
mv task.txt handed-over 2>/dev/null && cat handed-over
"""
WATCH = ('Use the Monitor tool on this command: tail -n0 -F news.txt . Every line in it is something a person says to you. '
         'After starting it, say only: ready.')
SAY = re.compile(r'\s*sh say\.sh\s')


def jobs():
    trial = [dict(kind='trial', model='opus', level='medium', way='plugin', after=4, task=n, wording=w, again=k, text=1, question='work') for n in NAMES for w in range(3) for k in range(2)]
    ways = [dict(kind='ways', model=m, level=l, way=way, after=4, task=NAMES[(i + 2 * t) % 4], wording=(i + t) % 3, text=t, question=q)
            for i, way in enumerate(WAYS) for m, l, t, q in (('opus', 'medium', 1, 'work'), ('sonnet', 'high', 0, 'other'))]
    alone = [dict(kind='alone', model=m, level=l, task=n) for m, l in WHOLE for n in NAMES]
    return trial, ways, alone


def result(task, text):
    """The place where the agent gives its result. "At the end I will write one line, RESULT, with the answer" is only an announcement: a colon and a number must follow, or the right answer."""
    for m in re.finditer(r'RESULT', text or ''):
        end = re.match(r'\W*(.+)', text[m.end():], re.S)
        if end and (task == 'seats' or re.match(r'\W{0,6}:[^\n]*\d', text[m.end():]) or correct(task, end[1])):
            return end


def one(folder, job, record=None):
    r = dict(job, started=time.strftime('%F %T'))
    whole = job.get('usual') or WHOLE[job['model'], job['level']]
    s = Session(folder, job['model'], job['level'], record)
    try:
        if job.get('way') == 'monitor':
            open(folder + '/news.txt', 'w').close()
            s.type(WATCH)
            end = time.time() + 40
            while time.time() < end and not any(who == 'assistant' and b['type'] == 'text' for _, who, c in s.rows() for b in c):
                time.sleep(.4)
            time.sleep(2)
        for f in ('asked', 'task.txt', 'handed-over'):
            if os.path.exists(folder + '/' + f):
                os.remove(folder + '/' + f)
        with open(folder + '/say.sh', 'w') as f:
            f.write(START)
        puzzle = 'Your task: ' + TASKS[job['task']][0]
        t0 = time.time()
        s.type(TASK)
        begun = t1 = None
        words = None

        def in_log():
            return next((t for t, who, c in s.rows() if t > t0 and who == 'user' and puzzle[:40] in json.dumps(c, ensure_ascii=False)), None)

        def read():
            nonlocal begun
            if begun and 'began_at' not in r and in_log():   # now the log tells the exact start: move our times to it
                exact = in_log()
                for k in ('number_at', 'interrupted_after'):
                    if k in r:
                        r[k] = round(r[k] + begun - exact, 3)
                begun, r['began_at'] = exact, utc(exact)
            for t, who, c in s.rows():
                if t < t0 or not begun or t <= begun:
                    continue
                since = round(t - begun, 3)
                for b in c:
                    if who == 'assistant':
                        text = b.get('text') if b['type'] == 'text' else str(b['input'].get('command', '')) if b['type'] == 'tool_use' else ''
                        end = result(job['task'], text)
                        if end and 'number_at' not in r:                       # number_at: the result, whatever its kind
                            r['number_at'], r['number'], r['right'] = since, end[1][:120], correct(job['task'], end[1])
                        if 'arrived_after' in r and t >= t1 + r['arrived_after'] and b['type'] == 'tool_use' and SAY.match(text) and 'first' not in r:      # not the result that it speaks before the words arrive
                            r['first'], r['said'] = round(t - t1, 3), text[:260]
                        if 'arrived_after' in r and t >= t1 + r['arrived_after'] and b['type'] == 'text' and 'RESULT' not in text and 'text_after' not in r:
                            r['text_after'], r['wrote'] = round(t - t1, 3), text[:260]
                    if t1 and who == 'user' and t >= t1 and 'arrived_after' not in r and words in json.dumps(c, ensure_ascii=False):
                        r['arrived_after'] = round(t - t1, 3)
                        r['task_repeated'] = 'answers with your task' in json.dumps(c)

        while time.time() - t0 < 60 and not begun:        # its first spoken sentence is out: from here on it calculates
            if stuck(s, r):
                return r
            if os.path.exists(folder + '/asked') and not os.path.exists(folder + '/handed-over') and not os.path.exists(folder + '/task.txt'):
                with open(folder + '/task.tmp', 'w') as f:
                    f.write(puzzle + '\n')
                os.rename(folder + '/task.tmp', folder + '/task.txt')
            # say.sh has handed the task over: from here on it can calculate. The log would do too, but sometimes a line is written to it many seconds late.
            begun = os.stat(folder + '/handed-over').st_ctime if os.path.exists(folder + '/handed-over') else None
            time.sleep(.05)
        r['session'] = s.id
        if not begun:
            return dict(r, state='not reached')
        if job['kind'] not in ('alone', 'length', 'try'):
            while time.time() - begun < job['after']:
                time.sleep(.02)
            read()
            if 'number_at' in r:
                return dict(r, state='finished before')
            words = QUESTIONS[job['question']][job['wording']]
            t1, end = s.interrupt(job['way'], say_words(job['question'], job['wording'], job['text']))
            r.update(interrupted_after=round(t1 - begun, 3), handed_over_after=round(end - t1, 3), interrupted_at=utc(t1), words=words)
            if abs(r['interrupted_after'] - job['after']) > .5:      # a technical failure of ours: run again
                return dict(r, state='cut at the wrong moment')
        limit, quiet = max(2 * whole + 30, 90), None         # the new tasks may take longer than the multiplication
        since = t1 or begun
        while time.time() - since < limit:
            read()
            if stuck(s, r):
                return r
            answered = job['kind'] in ('alone', 'length', 'try') or 'first' in r
            if answered and 'number_at' in r:
                break
            if s.idle() and time.time() - since > 3:       # it has stopped working; make sure of it for five seconds
                quiet = quiet or time.time()
                if time.time() - quiet > 5:
                    break
            else:
                quiet = None
            time.sleep(.4)
        time.sleep(1)
        read()
        if t1:
            if 'arrived_after' not in r:
                return dict(r, state='message did not arrive')
            r['request_after'] = next((round(t - t1, 3) for t in s.requests() if t >= t1), None)
            if 'number_at' in r:
                r['number_after'] = round(r['number_at'] - r['interrupted_after'], 3)
        elif 'number_at' in r:
            r['calculated_for'] = r['number_at']
        r['end'] = 'number' if 'number_at' in r else 'gave up' if s.idle() else 'still calculating'
        r['screen'] = s.screen()[-500:]
        return dict(r, state='counts')
    finally:
        s.close()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--part', choices=('try', 'length', 'all', 'new', 'twice'))
    p.add_argument('--jobs', help='a list made by plan_main.py; it is run in the order in which it stands there')
    p.add_argument('--skip', type=int, default=0, help='leave out the first ones, which have already run')
    p.add_argument('--first', type=int, default=10**6, help='stop after this many')
    p.add_argument('--show', action='store_true')
    p.add_argument('--at-once', type=int, default=5)
    p.add_argument('--seed', type=int, default=20261230)
    p.add_argument('--out', default=HERE + '/small.jsonl')
    p.add_argument('--casts')
    a = p.parse_args()
    trial, ways, alone = jobs()
    twice = [dict(j, again=k) for j in alone if j['task'] != 'seats' for k in range(2)]
    new = [dict(kind='try', model=m, level='medium', task=n) for m, n in zip(('opus', 'sonnet', 'haiku'), ('walk', 'route', 'multiply'))]
    first = [w for w in ways if w['text'] == 1]
    todo = first if a.part == 'try' else ways + trial + alone
    if a.part in ('new', 'twice'):
        todo = dict(new=new, twice=twice)[a.part]
    if a.part == 'length':
        todo = [dict(kind='length', model='opus', level='medium', task=n, again=k) for n in ('walk', 'seats') for k in range(2)]
    if a.jobs:
        todo = json.load(open(a.jobs))[a.skip:a.skip + a.first]
    if a.show:
        for j in todo:
            print(json.dumps(j))
        return
    if not a.jobs:
        random.Random(a.seed).shuffle(todo)
    if a.casts:
        os.makedirs(a.casts, exist_ok=True)
    work, lock = queue.Queue(), threading.Lock()
    for i, j in enumerate(todo):
        work.put((a.skip + i + 1, j))
    print('%d runs' % len(todo), flush=True)

    def worker(n):
        folder = tempfile.gettempdir() + '/interrupt-test/small%d' % n
        os.makedirs(folder, exist_ok=True)
        while True:
            try:
                place, job = work.get_nowait()
            except queue.Empty:
                return
            for attempt in (1, 2, 3):                      # only technical failures are made again; every attempt stays in the file
                name = '-'.join(str(job[k]) for k in ('kind', 'model', 'level', 'way', 'task', 'share', 'text', 'question', 'wording', 'again') if k in job)
                try:
                    r = one(folder, job, a.casts and '%s/%s%s.cast' % (a.casts, name, '' if attempt == 1 else '-attempt%d' % attempt))
                except Exception as e:
                    r = dict(job, state='did not start', error=repr(e)[:300])
                r.update(place=place, file=name, part=a.part or a.jobs, attempt=attempt, seed=a.seed, kit=KIT)
                with lock:
                    with open(a.out, 'a') as f:
                        f.write(json.dumps(r, ensure_ascii=False) + '\n')
                    print(place, name, {k: r.get(k) for k in ('state', 'interrupted_after', 'arrived_after', 'first', 'said', 'number_after', 'calculated_for', 'right', 'end', 'error', 'trouble') if r.get(k) is not None}, flush=True)
                if r['state'] == 'trouble':
                    while not work.empty():
                        work.get_nowait()
                    print('STOPPED:', r['trouble'], flush=True)
                    return
                if r['state'] in ('counts', 'finished before'):
                    break

    ts = [threading.Thread(target=worker, args=(i,)) for i in range(a.at_once)]
    [t.start() for t in ts]
    [t.join() for t in ts]


if __name__ == '__main__':
    main()
