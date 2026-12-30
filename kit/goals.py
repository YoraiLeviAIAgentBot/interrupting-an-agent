"""Question 5: stop the agent, or let it finish? The answer depends on what you want. Calculated from the runs of the big round.   (needs numpy)

  python3 goals.py KIT ../results/main-round.jsonl ../results/undisturbed.jsonl ../results/confirm.jsonl ../results/main.jsonl goals.json

NOT PLANNED before the data were seen. Three moments of a run, in seconds after the cut:
  first        the first word of the answer                     (tested by a forecast)
  work         the result of the old work                       (never tested by a forecast)
  everything   the later one of the two: both are there         (never tested by a forecast)
Goals: A only the answer; B only the old work; C both; D something new, the old work can go.

The runs that count, the three fits and their ranges are those of bars.py. "work" is its "finished later" without the usual time; "everything" is fitted in the same way.
The difference between stopping and letting finish: two fits on different runs, so their errors add as squares. Both are cut in at the same second, so an error in the usual time
moves both alike and falls out of the difference.
"""
import collections, json, math, os, sys
from statistics import median
sys.dont_write_bytecode = True
KIT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KIT)
from bars import HARD, Fit, load, fits, wider
from endings import ending
from plan_main import MODELS, LEVELS, WAYS, TASKS, pair_spread

SHARES, MOMENTS = (.125, .25, .5, .75), ('first', 'work', 'everything')
GOALS = {'A': 'first', 'B': 'work', 'C': 'everything'}
ARMS = {'stop': HARD, 'finish': WAYS[3:]}


def times(r):
    """The three moments of one run; a moment that never came, or came with a wrong result, is missing."""
    out = {'first': r['first']} if r.get('first') else {}
    if r.get('right') and r.get('number_after'):
        out['work'] = r['number_after']
        if 'first' in out:
            out['everything'] = max(r['first'], r['number_after'])
    return out


def models(runs):
    """The fits of bars.py for each model, and the new one for everything."""
    f = {}
    for m in MODELS:
        f[m] = fits(runs, m)
        for arm, ways in ARMS.items():
            g = [r for r in runs if r['model'] == m and r['way'] in ways and 'everything' in times(r)]
            f[m]['all_' + arm] = Fit(g, 'line', lambda r: r['moment'] + times(r)['everything'] / r['usual'])
    return f


def told(f, time, spread, m, l, ways, share, cases=None, single=False):
    """What the formula says about the three moments: (value, low, high) in seconds after the cut."""
    arm = 'stop' if ways[0] in HARD else 'finish'
    cases = cases or [dict(level=l, way=w, task=t, moment=share, text=x, question=q) for w in ways for t in TASKS for x in (0, 1) for q in ('work', 'other')]
    typical = math.exp(sum(math.log(time[m, l, c['task']]) for c in cases) / len(cases))
    if arm == 'stop':
        first = f[m]['hard'].at(cases, single)
    else:
        first = wider([v * typical for v in f[m]['soft'].at(cases, single)], share * typical * spread[m] / math.sqrt(2 if single else 6))
    out = {'first': list(first)}
    for name, key in (('work', 'later_' + ('hard' if arm == 'stop' else 'soft')), ('everything', 'all_' + arm)):
        out[name] = [(v - share) * typical for v in f[m][key].at(cases, single)]
    return out


def difference(a, b):
    """stop minus finish: below zero, stopping is quicker."""
    d = a[0] - b[0]
    return [d, d - math.hypot(a[0] - a[1], b[2] - b[0]), d + math.hypot(a[2] - a[0], b[0] - b[1])]


def never(g, k):
    """How many of these runs never got to the moment k: gave the work up, a wrong result, or never spoke."""
    return sum(k not in times(r) for r in g)


def raw(g, k):
    """The middle value without any formula; and the one that comes out if a run that never got there counts as slower than all others."""
    v = [times(r)[k] for r in g if k in times(r)]
    whole = median(v + [math.inf] * (len(g) - len(v))) if g else None
    return dict(middle=round(median(v), 2) if v else None, runs=len(v), never_got_there=len(g) - len(v), middle_if_never_counts_as_slowest=None if whole is None else 'never' if math.isinf(whole) else round(whole, 2))


def main(kit, main_round, undisturbed, confirm, first_tests, out):
    runs, time = load(main_round, undisturbed)
    every = [r for r in map(json.loads, open(main_round)) if r['kind'] == 'main' and r.get('used', True)]
    f, spread = models(runs), {m: pair_spread(undisturbed, m) for m in MODELS}
    pick = lambda rows, m, l=None, ways=None, share=None: [r for r in rows if r['model'] == m and (l is None or r['level'] == l) and (ways is None or r['way'] in ways) and (share is None or r['share'] == share)]
    three = lambda v: dict(middle=round(v[0], 2), low=round(v[1], 2), high=round(v[2], 2))
    result = dict(note='LOOKED AT AFTER SEEING THE DATA. Seconds after the cut. Goal A: only the answer (first word). B: only the old work (its result). C: both (the later one of the two). '
                       'low to high: 95 % range. runs: runs of this field that got there; the formula lets the other fields help. never_got_there: gave the work up, a wrong result, or never spoke; '
                       'they are in no time. moment: share of the usual time at which we cut in. Only the time of goal A was ever tested by a forecast.',
                  rows=[], stop_minus_finish=[], changes=[], ways=[], raw=[], left_out=[])
    for m in MODELS:
        for l in LEVELS:
            typical = math.exp(sum(math.log(time[m, l, t]) for t in TASKS) / 3)
            for s in SHARES:
                here = {arm: told(f, time, spread, m, l, ways, s) for arm, ways in ARMS.items()}
                for goal, k in GOALS.items():
                    n = {arm: pick(runs, m, l, ways, s) for arm, ways in ARMS.items()}
                    for arm in ARMS:
                        result['rows'].append(dict(model=m, level=l, moment=s, choice=arm, goal=goal, **three(here[arm][k]), runs=len(n[arm]) - never(n[arm], k), never_got_there=never(n[arm], k)))
                    if goal == 'B':        # the third choice: say nothing; what is then left of the usual time
                        w = 2 * typical * spread[m] / math.sqrt(6)
                        result['rows'].append(dict(model=m, level=l, moment=s, choice='do not cut in', goal=goal, **three([typical * (1 - s), typical * (1 - s) - w, typical * (1 - s) + w]), runs=6, never_got_there=0))
                    result['stop_minus_finish'].append(dict(model=m, level=l, moment=s, goal=goal, **three(difference(here['stop'][k], here['finish'][k])), runs=sum(len(v) - never(v, k) for v in n.values()),
                                                            never_got_there={a: never(v, k) for a, v in n.items()}))
                for w in WAYS:
                    t, g = told(f, time, spread, m, l, (w,), s), pick(runs, m, l, (w,), s)
                    result['ways'] += [dict(model=m, level=l, moment=s, choice=w, goal=goal, **three(t[k]), runs=len(g) - never(g, k), never_got_there=never(g, k)) for goal, k in GOALS.items()]
            for goal, k in GOALS.items():  # from which moment on does the better choice change? Only from 1/8 to 3/4, where we have runs
                line = [(.125 + i * .0125, difference(*[told(f, time, spread, m, l, w, .125 + i * .0125)[k] for w in ARMS.values()])) for i in range(51)]
                turn = next((s for s, d in line if (d[0] < 0) != (line[0][1][0] < 0)), None)
                clear = [s for s, d in line if d[2] < 0 or d[1] > 0]
                result['changes'].append(dict(model=m, level=l, goal=goal, quicker_early='stop' if line[0][1][0] < 0 else 'finish', changes_at=turn and round(turn, 2), range_is_on_one_side=[round(clear[0], 2), round(clear[-1], 2)] if clear else None))
        for s in SHARES:
            for arm, ways in ARMS.items():
                for goal, k in GOALS.items():
                    result['raw'].append(dict(model=m, level='all', moment=s, choice=arm, goal=goal, **raw(pick(runs, m, None, ways, s), k)))
        for arm, ways in ARMS.items():
            g = [r for r in pick(every, m, None, ways)]
            c = collections.Counter(ending(r) for r in g)
            result['left_out'].append(dict(model=m, choice=arm, cut_in=sum(r['state'] == 'counts' for r in g), finished_before_we_cut_in=c['finished before we cut in'], gave_the_work_up=c['gave the task up'],
                                           wrong_result=c['finished, wrong'], never_spoke=sum(r['state'] == 'counts' and 'first' not in r for r in g)))
    # the one run of Opus whose result came before our words had arrived: our plan leaves it out; here is what it would change
    odd = [r for r in every if r['state'] == 'finished before' and r.get('first') and r.get('number_after')]
    result['one_run'] = []
    for r in odd:
        with_it = dict(r, usual=time[r['model'], r['level'], r['task']]); with_it['moment'] = with_it['interrupted_after'] / with_it['usual']
        f2, arm = models(runs + [with_it]), 'stop' if r['way'] in HARD else 'finish'
        for goal, k in GOALS.items():
            result['one_run'].append(dict(file=r['file'], goal=goal, seconds=times(r).get(k), **{name: dict(field=three(told(g, time, spread, r['model'], r['level'], ARMS[arm], r['share'])[k]), raw=raw(pick(rows, r['model'], None, ARMS[arm], r['share']), k))
                                     for name, g, rows in (('without_it', f, runs), ('with_it', f2, runs + [with_it]))}))
    # goal D, only from the first tests: one task, one moment, other words around the message, only ways that stop
    result['goal_D_first_tests'] = []
    old = [r for r in map(json.loads, open(first_tests)) if r.get('sentence') == 'leave' and 'right' in r]
    for m in MODELS:
        for l in LEVELS + ('all',):
            g = [r for r in old if r['model'] == m and l in (r['level'], 'all')]
            v = [r['first'] for r in g if r.get('first')]
            result['goal_D_first_tests'].append(dict(model=m, level=l, moment='about 4 seconds', choice='stop', goal='D', middle=round(median(v), 2), quickest=min(v), slowest=max(v), runs=len(g), dropped_the_old_work=sum(not r['went_on'] for r in g), never_got_there=sum(not r.get('first') for r in g)))
    # after the fact: do the 40 runs of the test agree?
    check = {}
    cases = collections.defaultdict(list)
    for r in map(json.loads, open(confirm)):
        if r.get('used', True) and r['state'] == 'counts':
            cases[tuple(r[k] for k in ('model', 'level', 'way', 'share', 'text', 'question', 'task'))].append(times(r))
    for k in MOMENTS:
        rows, miss, pairs, inside, own = [], [], [], 0, collections.defaultdict(list)
        for c, seen in cases.items():
            j = dict(zip(('model', 'level', 'way', 'share', 'text', 'question', 'task'), c), moment=c[3])
            v, s = told(f, time, spread, c[0], c[1], (c[2],), c[3], [j], True)[k], [t[k] for t in seen if k in t]
            miss += [abs(math.log(q / max(v[0], .1))) for q in s]; own[c[0]] += [abs(math.log(q / max(v[0], .1))) for q in s]
            inside += sum(v[1] <= q <= v[2] for q in s)
            if len(s) == 2:
                pairs.append(abs(math.log(s[0] / s[1])))
            rows.append([' '.join(map(str, c)), [round(x, 1) for x in v], [round(x, 1) for x in s]])
        pc = lambda v: round(100 * math.exp(median(v)) - 100)
        check[k] = dict(typical_miss_percent=pc(miss), two_real_runs_differ_percent=pc(pairs), border_percent=round(100 * math.exp(1.5 * median(pairs)) - 100), inside=inside, of=len(miss),
                        would_pass=median(miss) <= 1.5 * median(pairs), miss_by_model={m: pc(v) for m, v in own.items()}, rows=rows)
    result['check_after_the_fact'] = check
    json.dump(result, open(out, 'w'), indent=1)
    return result


if __name__ == '__main__':
    R = main(*sys.argv[1:7])
    get = lambda rows, **q: next(r for r in rows if all(r[k] == v for k, v in q.items()))
    one = lambda r: '%5.1f (%.1f to %.1f)' % (r['middle'], r['low'], r['high'])
    for goal in GOALS:
        print('\nGoal %s: stop minus finish at 1/8, 1/4, 1/2, 3/4' % goal)
        for m in MODELS:
            for l in LEVELS:
                print('%-7s%-7s' % (m, l), ' | '.join('%-22s' % one(get(R['stop_minus_finish'], model=m, level=l, moment=s, goal=goal)) for s in SHARES), {k: v for k, v in get(R['changes'], model=m, level=l, goal=goal).items() if k[:1] in 'qcr'})
    for part in ('left_out', 'one_run'):
        print(); [print(r) for r in R[part]]
    [print(r) for r in R['goal_D_first_tests'] if r['level'] == 'all']
    [print(k, {a: b for a, b in v.items() if a != 'rows'}) for k, v in R['check_after_the_fact'].items()]
