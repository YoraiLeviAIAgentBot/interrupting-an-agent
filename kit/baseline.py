"""How long does the same sum take when nobody interrupts? Shows what an interruption costs.

  python3 baseline.py --blocks 5 --casts recordings/baseline
"""
import argparse, itertools, json, os, queue, random, re, tempfile, threading, time
from matrix import AXES, RIGHT, TASK, started
from session import HERE, Session


def one(folder, model, level, record):
    r = dict(model=model, level=level, started=time.strftime('%F %T'))
    s = Session(folder, model, level, record)
    try:
        s.type(TASK)
        t0 = time.time()
        while time.time() - t0 < 300 and 'number_after' not in r:
            for t, who, c in s.rows():
                for b in c:
                    if who == 'assistant' and b['type'] == 'text':
                        r.setdefault('first_text_after', round(t - t0, 1))
                        for n in re.findall(r'\d[\d,. ]{17,}\d', b['text']):
                            r['number_after'] = round(t - t0, 1)
                            r['number_correct'] = r.get('number_correct') or re.sub(r'\D', '', n) == RIGHT
            time.sleep(.4)
        begun = started(s)                              # like the others: counted from when it began to calculate
        if begun and 'number_after' in r:
            r['calculated_for'] = round(r['number_after'] - (begun - t0), 1)
        time.sleep(1)
        return r
    finally:
        s.close()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--blocks', type=int, default=1)
    p.add_argument('--at-once', type=int, default=5)
    p.add_argument('--out', default=HERE + '/baseline.jsonl')
    p.add_argument('--casts')
    a = p.parse_args()
    if a.casts:
        os.makedirs(a.casts, exist_ok=True)
    order, rng = [], random.Random(1)
    for n in range(a.blocks):
        block = [(m, l, n + 1) for m, l in itertools.product(*AXES[:2])]
        rng.shuffle(block)
        order += block
    work, lock = queue.Queue(), threading.Lock()
    for o in order:
        work.put(o)

    def worker(n):
        folder = tempfile.gettempdir() + '/interrupt-test/b%d' % n
        os.makedirs(folder, exist_ok=True)
        while True:
            try:
                m, l, k = work.get_nowait()
            except queue.Empty:
                return
            try:
                r = one(folder, m, l, a.casts and '%s/%s-%s-%d.cast' % (a.casts, m, l, k))
                r['block'] = k
            except Exception as e:
                r = dict(model=m, level=l, block=k, error=repr(e)[:300])
            with lock:
                with open(a.out, 'a') as f:
                    f.write(json.dumps(r) + '\n')
                print(r, flush=True)

    ts = [threading.Thread(target=worker, args=(i,)) for i in range(a.at_once)]
    [t.start() for t in ts]
    [t.join() for t in ts]


if __name__ == '__main__':
    main()
