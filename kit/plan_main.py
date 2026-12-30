"""Turns the chosen combinations into the list of jobs for the big round.

  python3 plan_main.py ../plan-design-2.json ../results/undisturbed.jsonl jobs-main.json      360 with an interruption + 15 without, one mixed order
  python3 plan_main.py ../plan-confirm.json ../results/undisturbed.jsonl jobs-confirm.json    the 20 for the test of the forecast, twice each

A design line: [model, level, way, moment, text, question, task] as numbers. Each cell of model, level and task has its own usual time: the geometric middle of its
undisturbed runs, or level x task if that fits (see usual). The moment is a share of it. One that would come earlier than one second after the start is moved to the
next later moment that the plan doesn't have yet (rule in plan-doe.md), and printed.
"""
import json, math, random, sys
from statistics import mean

MODELS, LEVELS = ('opus', 'sonnet', 'haiku'), ('low', 'medium', 'high', 'xhigh', 'max')
WAYS, SHARES = ('plugin', 'key', 'escape', 'enter', 'plugin-gentle', 'monitor'), (.125, .25, .5, .75)
QUESTIONS, TASKS = ('work', 'other'), ('multiply', 'walk', 'route')


FITS = {'opus': .19, 'sonnet': .19, 'haiku': .35}      # fixed before the 90 were looked at


def usual(source, tell=False):
    """Usual time of each model, level and task. If level x task fits a model (left over at most FITS), that: it leans on more runs. Else the middle of the cell's own runs."""
    times, result = {}, {}
    for r in map(json.loads, open(source)):
        if r['state'] == 'counts' and r.get('right') and r.get('calculated_for'):
            times.setdefault((r['model'], r['level'], r['task']), []).append(math.log(r['calculated_for']))
    for m in MODELS:
        own = {k: v for k, v in times.items() if k[0] == m}
        cells = {k: mean(v) for k, v in own.items()}
        if not cells:
            continue
        level = {l: 0. for l in LEVELS}
        task = {t: 0. for t in TASKS}
        for _ in range(200):                             # least squares for level + task, also when a run is missing
            for l in LEVELS:
                level[l] = mean([y - task[k[2]] for k, v in own.items() if k[1] == l for y in v] or [0])
            for t in TASKS:
                task[t] = mean([y - level[k[1]] for k, v in own.items() if k[2] == t for y in v] or [0])
        n = sum(map(len, own.values()))
        left = math.sqrt(sum((y - level[k[1]] - task[k[2]]) ** 2 for k, v in own.items() for y in v) / max(n - 7, 1))
        fits = left <= FITS[m] or len(cells) < 15
        if tell:
            print('%s: level x task leaves %.3f -> %s' % (m, left, 'used' if fits else 'does not fit, own runs'))
        result.update({(m, l, t): math.exp(level[l] + task[t]) for l in LEVELS for t in TASKS} if fits else {k: math.exp(v) for k, v in cells.items()})
    return result


def pair_spread(source, model):
    """How much two runs of the same model, level and task differ (one run's spread, logarithms)."""
    times = {}
    for r in map(json.loads, open(source)):
        if r['state'] == 'counts' and r.get('right') and r.get('calculated_for') and r['model'] == model:
            times.setdefault((r['level'], r['task']), []).append(math.log(r['calculated_for']))
    pairs = [v for v in times.values() if len(v) == 2]
    return math.sqrt(sum((a - b) ** 2 for a, b in pairs) / 2 / len(pairs))


def main(design, undisturbed, out):
    rng, time, jobs, early = random.Random(20261230), usual(undisturbed, True), [], []
    confirm = 'confirm' in design
    lines = [tuple(x) for x in json.load(open(design))]
    taken = set(lines)
    for m, l, w, k, text, q, t in lines:
        cell = (MODELS[m], LEVELS[l], TASKS[t])
        after = SHARES[k] * time[cell]
        if after < 1:
            old = k
            k = next((j for j in range(k + 1, 4) if SHARES[j] * time[cell] >= 1 and (m, l, w, j, text, q, t) not in taken), None)
            early.append((*cell, WAYS[w], SHARES[old], round(after, 2), '->', SHARES[k] if k is not None else 'left out'))
            if k is None:
                continue
            taken.add((m, l, w, k, text, q, t))
            after = SHARES[k] * time[cell]
        for again in range(2 if confirm else 1):
            jobs.append(dict(kind='confirm' if confirm else 'main', model=cell[0], level=cell[1], way=WAYS[w], share=SHARES[k], after=round(after, 2), usual=round(time[cell], 2),
                             text=text, question=QUESTIONS[q], task=cell[2], wording=rng.randrange(3), again=again))
    if not confirm:
        for i, (m, l) in enumerate((m, l) for m in MODELS for l in LEVELS):      # does the evening drift?
            t = TASKS[i % 3]
            jobs.append(dict(kind='alone', model=m, level=l, task=t, again=9, usual=round(time[m, l, t], 2)))
    rng.shuffle(jobs)
    json.dump(jobs, open(out, 'w'), indent=0)
    print('%d jobs; moved because earlier than one second: %d' % (len(jobs), len(early)), early)


if __name__ == '__main__':
    main(*sys.argv[1:4])
