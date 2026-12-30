"""The dots under the bars, one rule for all pictures: blue = first word of the reply, brown = old work complete. Every dot is one real run."""
from bars import load, HARD
BLUE, BROWN = '#1f5fbf', '#a34a1c'


def real(main_round, undisturbed, model='opus'):
    return [r for r in load(main_round, undisturbed)[0] if r['model'] == model and r.get('first') and r.get('number_after') and r.get('right')]


def pick(runs, stop, **same):
    return [r for r in runs if (r['way'] in HARD) == bool(stop) and all(r[k] == v for k, v in same.items())]


def seconds(runs, stop, task):
    """Reply and work of each run, for a task that takes `task` seconds; a reply after a stop does not depend on the task and keeps its own seconds."""
    return sorted(r['first'] if stop else r['first'] / r['usual'] * task for r in runs), sorted(r['number_after'] / r['usual'] * task for r in runs)


def cloud(xs, y, colour, strong=True, lanes=3, step=6.5):
    out, last = '', []
    for x in sorted(xs):
        lane = 0
        while any(a == lane and x - b < 9 for a, b in last[-8:]):
            lane += 1
        last.append((lane, x))
        out += '<circle cx="%.1f" cy="%.1f" r="4" fill="%s" fill-opacity="%s" stroke="#fff" stroke-width=".8"/>' % (x, y + min(lane, lanes - 1) * step, colour, '.85' if strong else '.22')
    return out
