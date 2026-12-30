"""Is the thought lost, or does the model only need a few seconds to find its way back? Interrupt at different moments.

  python3 later.py --blocks 5 --at-once 5 --out ../results/later.jsonl --casts ../recordings/later

The plan, written before the first run: ../plan-later.md. "Wait, how far are you?" by Plugin: hard, after 2, 4, 8 and 12 seconds
of calculating, and once without an interruption, in random order inside each block.
"""
import argparse, json, os, queue, random, tempfile, threading
import baseline, matrix
from session import HERE

AFTER = (None, 2, 4, 8, 12)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--model', default='opus')
    p.add_argument('--level', default='xhigh')
    p.add_argument('--blocks', type=int, default=1)
    p.add_argument('--at-once', type=int, default=5)
    p.add_argument('--seed', type=int, default=1)
    p.add_argument('--out', default=HERE + '/later.jsonl')
    p.add_argument('--casts')
    a = p.parse_args()
    if a.casts:
        os.makedirs(a.casts, exist_ok=True)
    work, lock, rng = queue.Queue(), threading.Lock(), random.Random(a.seed)
    for n in range(a.blocks):
        block = list(AFTER)
        rng.shuffle(block)
        for after in block:
            work.put((after, n + 1))

    def worker(n):
        folder = tempfile.gettempdir() + '/interrupt-test/later%d' % n
        os.makedirs(folder, exist_ok=True)
        while True:
            try:
                after, block = work.get_nowait()
            except queue.Empty:
                return
            for attempt in (1, 2, 3):
                cast = a.casts and '%s/%s-%s-%s-%d%s.cast' % (a.casts, a.model, a.level, 'alone' if after is None else '%ds' % after, block, '' if attempt == 1 else '-attempt%d' % attempt)
                try:
                    if after is None:
                        r = baseline.one(folder, a.model, a.level, cast)
                    else:
                        r = matrix.one(folder, a.model, a.level, 'plugin', 'how far', 'The user', cast, after=after, patience=60)
                except Exception as e:
                    r = dict(model=a.model, level=a.level, error=repr(e)[:300])
                r.update(after=after, block=block, attempt=attempt, seed=a.seed, kit=matrix.KIT)
                with lock:
                    with open(a.out, 'a') as f:
                        f.write(json.dumps(r, ensure_ascii=False) + '\n')
                    print(after, {k: r.get(k) for k in ('state', 'interrupted_after', 'first', 'number_after', 'calculated_for', 'error', 'trouble')}, flush=True)
                if r.get('state') == 'trouble':
                    while not work.empty():
                        work.get_nowait()
                    return
                if 'number_after' in r or 'right' in r:
                    break

    ts = [threading.Thread(target=worker, args=(i,)) for i in range(a.at_once)]
    [t.start() for t in ts]
    [t.join() for t in ts]


if __name__ == '__main__':
    main()
