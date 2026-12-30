"""The bars of the picture "who pays", calculated from the big round; and the forecasts for the 20 combinations that never ran.   (needs numpy)

  python3 bars.py forecast ../results/main-round.jsonl ../results/undisturbed.jsonl jobs-confirm.json forecasts.json     BEFORE the 20 run
  python3 bars.py bars ../results/main-round.jsonl ../results/undisturbed.jsonl bars.json [share]                         one bar for each model, level, hard or soft (cut in at half)
  python3 bars.py test forecasts.json ../results/confirm.jsonl                                                            did the forecasts hold?

Each model on its own. Three fits, because the three things behave differently:
  wait, hard ways   the model's own answer: factors that multiply (logarithms)
  wait, soft ways   the rest of the task and then the answer: a straight line over the moment, in shares of the usual time
  finished later    moment of the cut + time to the result - usual time: a straight line over the moment, in shares of the usual time
Runs without an answer or a result are counted and shown, not put in. Every number comes with its 95 % range.
"""
import json, math, sys
from statistics import median
import numpy as np
from plan_main import MODELS, LEVELS, WAYS, TASKS, usual, pair_spread

HARD = WAYS[:3]


def row(r, kind):
    """The explaining numbers of one run."""
    x = [1., r['moment'] - .5, r['text'] - .5, (r['question'] == 'other') - .5]
    x += [float(r['level'] == l) for l in LEVELS] + [(r['level'] == l) * (r['moment'] - .5) for l in LEVELS]
    x += [float(r['way'] == w) for w in WAYS] + [(r['way'] == w) * (r['text'] - .5) for w in WAYS] + [(r['way'] == w) * (r['moment'] - .5) for w in WAYS]
    x += [float(r['task'] == t) for t in TASKS] + [float((r['level'], r['task']) == (l, t)) for l in LEVELS for t in TASKS]
    x += [float((r['level'], r['way']) == (l, w)) for l in LEVELS for w in WAYS]
    return x


# how firmly each group is held near zero: the first four free, pairs held more (a pair must earn its place)
HOLD = np.array([0, .1, .1, .1] + [.1] * 5 + [4] * 5 + [.1] * 6 + [4] * 6 + [4] * 6 + [.1] * 3 + [4] * 15 + [4] * 30, float)


class Fit:
    def __init__(self, runs, kind, value):
        self.kind = kind
        X, y = np.array([row(r, kind) for r in runs]), np.array([value(r) for r in runs], float)
        size = np.ones(len(y))
        for _ in range(1 if kind == 'log' else 30):
            W = 1 / size ** 2
            H = np.linalg.inv(X.T @ (X * W[:, None]) + np.diag(HOLD) + 1e-9 * np.eye(X.shape[1]))
            b = H @ (X.T @ (W * y))
            if kind != 'log':
                size = np.maximum(np.abs(X @ b), .15 * np.median(np.abs(y)) + .05)
        self.b, self.H = b, H
        self.free = len(y) - np.trace(H @ (X.T @ (X * W[:, None])))
        self.sigma = math.sqrt((W * (y - X @ b) ** 2).sum() / self.free)

    def at(self, cases, single=False):
        """Mean over the cases with its range; single: the range for one new run instead."""
        x = np.mean([row(c, self.kind) for c in cases], axis=0)
        v = float(x @ self.b)
        var = self.sigma ** 2 * float(x @ self.H @ x)
        if single:
            var += self.sigma ** 2 * (1 if self.kind == 'log' else max(v, .1) ** 2)
        w = 2 * math.sqrt(var)
        return (math.exp(v), math.exp(v - w), math.exp(v + w)) if self.kind == 'log' else (v, v - w, v + w)


def load(main_round, undisturbed):
    time = usual(undisturbed)
    runs = [r for r in map(json.loads, open(main_round)) if r['kind'] == 'main' and r.get('used', True) and r['state'] == 'counts']
    for r in runs:
        r['usual'] = time[r['model'], r['level'], r['task']]
        r['moment'] = r['interrupted_after'] / r['usual']
    return runs, time


def fits(runs, model):
    g = [r for r in runs if r['model'] == model]
    hard, soft = [r for r in g if r['way'] in HARD], [r for r in g if r['way'] not in HARD]
    done = lambda v: [r for r in v if r.get('number_after') and r.get('right')]
    later = lambda r: r['moment'] + r['number_after'] / r['usual'] - 1 + 1      # plus one, so that the size of a run is its whole length
    return dict(hard=Fit([r for r in hard if r.get('first')], 'log', lambda r: math.log(r['first'])),
                soft=Fit([r for r in soft if r.get('first')], 'line', lambda r: r['first'] / r['usual']),
                later_hard=Fit(done(hard), 'line', later), later_soft=Fit(done(soft), 'line', later))


def four_of_five(parts, log=False):
    """One new run has one task and one way in, not the middle of all: each has its own centre and spread. The point that 80 % of this mixture reach."""
    lo, hi = -5., 9. if log else 400.
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if sum(.5 * (1 + math.erf((mid - c) / s / 2 ** .5)) for c, s in parts) < .8 * len(parts) else (lo, mid)
    return math.exp(hi) if log else hi


def in_time(f, kind, time, m, l, ways, share):
    """After how many seconds have four of five new runs replied, and after how many is their old work complete? share: one moment of the cut, or several mixed."""
    first, done = [], []
    for w, share in [(w, q) for w in ways for q in (share if isinstance(share, tuple) else (share,))]:
        for t in TASKS:
            cases, u = [dict(level=l, way=w, task=t, moment=share, text=x, question=q) for x in (0, 1) for q in ('work', 'other')], time[m, l, t]
            a, b = f[kind].at(cases, single=True), f['later_' + kind].at(cases, single=True)
            first.append((math.log(a[0]), math.log(a[2] / a[0]) / 2) if kind == 'hard' else (a[0] * u, (a[2] - a[0]) / 2 * u))
            done.append(((b[0] - share) * u, (b[2] - b[0]) / 2 * u))
    return four_of_five(first, kind == 'hard'), four_of_five(done)


def wider(v, extra):
    """The usual time itself comes from a few runs only: its error belongs into the range."""
    w = 2 * math.sqrt(((v[2] - v[0]) / 2) ** 2 + extra ** 2)
    return [v[0], v[0] - w, v[0] + w]


def bars(main_round, undisturbed, out, share=.5):
    share = float(share)
    runs, time = load(main_round, undisturbed)
    result = {}
    for m in MODELS:
        f, s = fits(runs, m), pair_spread(undisturbed, m)
        for l in LEVELS:
            for name, ways in [('hard', HARD), ('soft', WAYS[3:])] + [(w, (w,)) for w in WAYS]:      # the two bars of the picture, and each way on its own
                kind = 'hard' if ways[0] in HARD else 'soft'
                cases = [dict(level=l, way=w, task=t, moment=share, text=x, question=q) for w in ways for t in TASKS for x in (0, 1) for q in ('work', 'other')]
                typical = math.exp(sum(math.log(time[m, l, t]) for t in TASKS) / 3)
                scale = 1 if kind == 'hard' else typical
                wait = [v * scale for v in f[kind].at(cases)]
                late = [(v - 1) * typical for v in f['later_' + kind].at(cases)]
                unsure = typical * s / math.sqrt(6)
                if kind == 'soft':
                    wait = wider(wait, share * unsure)
                late = wider(late, unsure * (1 if kind == 'soft' else 1 - share))
                g = [r for r in runs if (r['model'], r['level']) == (m, l) and r['way'] in ways]
                result['%s %s %s' % (m, l, name)] = dict(wait=wait, in_time=in_time(f, kind, time, m, l, ways, share)[0], later=late, usual=typical, runs=len(g), heard=sum('first' in r for r in g), finished=sum(bool(r.get('right')) for r in g))
    json.dump(result, open(out, 'w'), indent=1)
    for k, v in result.items():
        print('%-20s wait %5.1f (%.1f to %.1f)   later %5.1f (%.1f to %.1f)   heard %d, finished %d of %d' % (k, *v['wait'], *v['later'], v['heard'], v['finished'], v['runs']))


def forecast(main_round, undisturbed, jobs, out):
    runs, time = load(main_round, undisturbed)
    f, result = {m: fits(runs, m) for m in MODELS}, {}
    for j in json.load(open(jobs)):
        j = dict(j, moment=j['share'])
        u, hard = time[j['model'], j['level'], j['task']], j['way'] in HARD
        v = f[j['model']]['hard' if hard else 'soft'].at([j], single=True)
        result[' '.join(str(j[k]) for k in ('model', 'level', 'way', 'share', 'text', 'question', 'task'))] = [round(q, 2) for q in (v if hard else wider([q * u for q in v], j['share'] * u * pair_spread(undisturbed, j['model']) / math.sqrt(2)))]
    json.dump(result, open(out, 'w'), indent=1)
    print(len(result), 'forecasts of the wait written down')


def test(forecasts, confirm):
    told, seen = json.load(open(forecasts)), {}
    for r in map(json.loads, open(confirm)):
        if r.get('used', True) and r['state'] == 'counts' and r.get('first'):
            seen.setdefault(' '.join(str(r[k]) for k in ('model', 'level', 'way', 'share', 'text', 'question', 'task')), []).append(r['first'])
    miss, pair, inside, count = [], [], 0, 0
    for k, v in told.items():
        s = seen.get(k, [])
        print('%-46s told %5.1f (%.1f to %.1f)   seen %s' % (k, *v, ', '.join('%.1f' % q for q in s) or 'no answer'))
        miss += [abs(math.log(q / max(v[0], .1))) for q in s]
        inside += sum(v[1] <= q <= v[2] for q in s)
        count += len(s)
        if len(s) == 2:
            pair.append(abs(math.log(s[0] / s[1])))
    a, b = median(miss), median(pair)
    print('typical miss %.0f %%, two real runs differ by %.0f %%; inside the range %d of %d -> %s' % (100 * math.exp(a) - 100, 100 * math.exp(b) - 100, inside, count, 'THE FORMULA HOLDS' if a <= 1.5 * b else 'THE FORMULA HAS FAILED: show only what was measured'))


if __name__ == '__main__':
    {'bars': bars, 'forecast': forecast, 'test': test}[sys.argv[1]](*sys.argv[2:])
