"""Every way in, against everything the agent can be doing at that moment.

  python3 ways.py --blocks 5            all 24, five times, in random order inside each block
  python3 ways.py --only monitor,think  one of them
States: idle, think, write, command.
"""
import argparse, itertools, json, os, queue, random, re, tempfile, threading, time
from matrix import stuck
from session import HERE, Session, utc

WAYS = ('key', 'escape', 'plugin', 'plugin-gentle', 'enter', 'monitor')
TASKS = {
    'think': 'Without any tools: multiply 819273645 by 546372918 in your head, digit by digit, then multiply the '
             'result by 90417, then that by 73519, and check everything twice. Write only the final number at the end.',
    'write': 'Write a story about a river in eight short chapters, about 60 words each. No tools.',
    'command': 'Run exactly this in the foreground and wait for it: sleep 20 ; then say done.'}
WATCH = ('Use the Monitor tool on this command: tail -n0 -F news.txt . Every line in it is a message for you: when one '
         'arrives, answer it at once in one short sentence. After starting it, say only: ready.')
WORDS = 'What is 7 times 8?'


ANSWER = re.compile(r'(?<![\d,])56(?![\d,]\d)')      # the number alone: the big result has 56 in it too


def texts(s, since):
    return [(t, b['text']) for t, who, c in s.rows() if who == 'assistant' and t > since for b in c if b['type'] == 'text']


def one(folder, way, state, model, level, record=None):
    r = dict(way=way, state=state, model=model, level=level)
    s = Session(folder, model, level, record)
    try:
        if way == 'monitor':
            open(folder + '/news.txt', 'w').close()
            s.type(WATCH)
            end = time.time() + 40
            while not texts(s, 0) and time.time() < end:
                time.sleep(.4)
            time.sleep(2)
        t0 = time.time()
        if state != 'idle':
            s.type(TASKS[state])
        reached = state == 'idle'
        while not reached and time.time() - t0 < 25:
            if state == 'think':
                reached = (s.seconds(TASKS[state]) or 0) >= 5
            elif state == 'write':
                reached = '\n●' in s.screen().split('❯ Write a ')[-1]
            else:
                reached = any(b['type'] == 'tool_use' and 'sleep' in json.dumps(b['input'])
                              for t, who, c in s.rows() if t > t0 - 1 for b in c)
            time.sleep(.2)
        if not reached or (state == 'think' and texts(s, t0)):
            return dict(r, counts=False)
        time.sleep(1)
        t1, r['handed_over_at'] = s.interrupt(way, WORDS)
        r['handed_over_after'] = round(r.pop('handed_over_at') - t1, 1)
        r['interrupted_at'], r['session'] = utc(t1), s.id    # on the clock of the session log
        while time.time() - t1 < 60 and 'answer_after' not in r:
            for t, x in texts(s, t1):
                if ANSWER.search(x) and len(x) < 200:
                    r['answer_after'] = round(t - t1, 1)
                    break
            time.sleep(.4)
        time.sleep(1)
        for t, who, c in s.rows():                      # did our words arrive, and when?
            if who == 'user' and t >= t1 and WORDS in json.dumps(c, ensure_ascii=False):
                r['arrived_after'] = round(t - t1, 3)
                r['task_repeated'] = state != 'idle' and TASKS[state][:40] in json.dumps(c, ensure_ascii=False)
                break
        if stuck(s, r):
            return dict(r, counts=False)
        if 'arrived_after' not in r and 'answer_after' not in r:
            return dict(r, counts=False, reason='message did not arrive')
        r['counts'] = True
        r['note'] = any('interrupted by user' in json.dumps(c) for _, who, c in s.rows() if who == 'user')
        old = [x for _, x in texts(s, t0) if not ANSWER.search(x) or len(x) >= 200]
        r['old_text'] = ' '.join(old)[-120:]
        r['screen'] = s.screen()[-700:]
        return r
    finally:
        s.close()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--only', nargs='*')
    p.add_argument('--at-once', type=int, default=4)
    p.add_argument('--blocks', type=int, default=1)
    p.add_argument('--seed', type=int, default=1)
    p.add_argument('--model', default='opus')
    p.add_argument('--level', default='medium')
    p.add_argument('--out', default=HERE + '/ways.jsonl')
    p.add_argument('--casts', help='folder for the recordings')
    a = p.parse_args()
    if a.casts:
        os.makedirs(a.casts, exist_ok=True)
    work, lock = queue.Queue(), threading.Lock()
    jobs, rng = [j for j in itertools.product(WAYS, ('idle', *TASKS)) if not a.only or ','.join(j) in a.only], random.Random(a.seed)
    for n in range(a.blocks):
        block = jobs[:]
        rng.shuffle(block)
        for j in block:
            work.put((j, n + 1))
    root = tempfile.gettempdir() + '/interrupt-test'

    def worker(n):
        folder = '%s/s%d' % (root, n)
        os.makedirs(folder, exist_ok=True)
        while True:
            try:
                job, n_run = work.get_nowait()
            except queue.Empty:
                return
            for attempt in (1, 2, 3):                   # a run that does not count is made again at once
                try:
                    r = one(folder, *job, a.model, a.level, a.casts and '%s/%s-%s-%d.cast' % (a.casts, *job, n_run))
                except Exception as e:
                    r = dict(way=job[0], state=job[1], counts=False, error=repr(e)[:300])
                r.update(block=n_run, attempt=attempt, seed=a.seed)
                with lock:
                    with open(a.out, 'a') as f:
                        f.write(json.dumps(r, ensure_ascii=False) + '\n')
                    print({k: v for k, v in r.items() if k != 'screen'}, flush=True)
                if r['counts']:
                    break

    ts = [threading.Thread(target=worker, args=(i,)) for i in range(a.at_once)]
    [t.start() for t in ts]
    [t.join() for t in ts]


if __name__ == '__main__':
    main()
