"""Chooses the runs of the main round: python3 design.py ../results/baseline.jsonl ../plan-design-2.json   (needs numpy, about 60 seconds)

Writes 360 of the 4,320 combinations as [model, level, way, moment, text, question, task] numbers (D-optimal, by exchanging one run at a
time). Each of the 45 groups of model, level and task gets exactly 8 runs. Prints how exactly the slope of question A and one bar of
question B would be known. The number of exchanges is fixed, so the same call gives the same design.
"""
import itertools, json, sys, time
import numpy as np

VERSIONS, SHARES = (3, 5, 6, 4, 2, 2, 3), np.array([.125, .25, .5, .75])  # model, level, way (0 to 2 hard), moment, text, question, task
GROUP = 8                                                             # runs for each model, level and task
ALL = np.array(list(itertools.product(*map(range, VERSIONS))))


def together(*columns):
    out = columns[0]
    for c in columns[1:]:
        out = np.einsum('ij,ik->ijk', out, c).reshape(len(out), -1)
    return out


def formula():
    one = []
    for i, v in enumerate(VERSIONS):
        base = np.linalg.qr(np.column_stack([np.ones(v), np.eye(v)[:, :v - 1]]))[0][:, 1:] * np.sqrt(v)
        one.append(base[ALL[:, i]])
    hard = np.where(ALL[:, 2] < 3, 1., -1.)[:, None]
    share = SHARES[ALL[:, 3]][:, None]
    share = (share - share.mean()) / share.std()
    pairs = [together(one[i], one[j]) for i, j in itertools.combinations(range(len(VERSIONS)), 2)]
    threes = [together(one[2], one[4], one[5]), together(hard, one[0], one[1]), together(share, hard, one[0]), together(share, hard, one[1])]
    return np.hstack([np.ones((len(ALL), 1))] + one + pairs + threes)


def choose(X, groups, rng, rounds=60):
    """Exchanges one run at a time for the best one of the same group that is not in yet, until a whole round changes nothing."""
    members = [np.flatnonzero(groups == g) for g in range(groups.max() + 1)]
    chosen = np.concatenate([rng.choice(m, GROUP, replace=False) for m in members])
    for _ in range(rounds):
        P, changed = np.linalg.inv(X[chosen].T @ X[chosen] + 1e-6 * np.eye(X.shape[1])), 0
        for i in rng.permutation(len(chosen)):
            a = X[chosen[i]]
            Q = P + np.outer(P @ a, a @ P) / (1 - a @ P @ a)
            free = np.setdiff1d(members[groups[chosen[i]]], np.delete(chosen, i))
            gain = np.einsum('ij,ij->i', X[free] @ Q, X[free])
            j = free[int(np.argmax(gain))]
            if gain.max() < a @ Q @ a * (1 + 1e-9):
                j = chosen[i]
            changed += j != chosen[i]
            P = Q - np.outer(Q @ X[j], X[j] @ Q) / (1 + X[j] @ Q @ X[j])
            chosen[i] = j
        if not changed:
            break
    return chosen


def main(baseline, out, tries=4):
    X, rng = formula(), np.random.default_rng(7)
    groups = (ALL[:, 0] * 5 + ALL[:, 1]) * 3 + ALL[:, 6]
    chosen = max((choose(X, groups, rng) for _ in range(tries)), key=lambda c: np.linalg.slogdet(X[c].T @ X[c])[1])
    runs = len(chosen)
    sharp = np.exp(np.linalg.slogdet(X[chosen].T @ X[chosen] / runs)[1] / X.shape[1])
    print('%d unknowns, %d different combinations, sharpness %.0f %%' % (X.shape[1], len(set(chosen)), 100 * sharp))
    json.dump(ALL[chosen].tolist(), open(out, 'w'))
    for i, name in enumerate(('model', 'level', 'way', 'moment', 'text', 'question', 'task')):
        print('  runs for each %s:' % name, np.bincount(ALL[chosen][:, i]).tolist())
    for a, b, name in ((0, 2, 'model and way'), (1, 2, 'level and way'), (2, 3, 'way and moment'), (2, 6, 'way and task'), (3, 6, 'moment and task')):
        n = np.bincount(ALL[chosen][:, a] * 10 + ALL[chosen][:, b])
        print('  runs for each %s: %d to %d' % (name, n[n > 0].min(), n.max()))
    P = np.linalg.inv(X[chosen].T @ X[chosen])
    bars = [X[(ALL[:, :3] == c).all(1)].mean(0) for c in itertools.product(range(3), range(5), range(6))]
    half = [X[(ALL[:, :4] == (*c, 2)).all(1)].mean(0) for c in itertools.product(range(3), range(5), range(6))]
    for what, rows in (('one bar (model, level, way), mean over the moments', bars), ('the same, cut in at half', half)):
        e = np.sqrt([x @ P @ x for x in rows])
        print('  %s, 95 %% range:' % what, ' / '.join('+-%.0f %% (worst %.0f %%) if a run lies %.0f %% off' % (100 * (np.exp(1.97 * np.median(e) * f) - 1), 100 * (np.exp(1.97 * e.max() * f) - 1), 100 * f) for f in (.14, .2, .3)))
    seconds = {}
    for r in map(json.loads, open(baseline)):
        seconds.setdefault((r['model'], r['level']), []).append(np.log(r['calculated_for']))
    D = ALL[chosen]
    for m, name in enumerate(('opus', 'sonnet', 'haiku')):
        spread = np.sqrt(np.mean([np.var(v, ddof=1) for k, v in seconds.items() if k[0] == name]))
        d = D[(D[:, 0] == m) & (D[:, 2] < 3)]
        Z = np.column_stack([np.ones(len(d)), SHARES[d[:, 3]], np.eye(15)[d[:, 1] * 3 + d[:, 6]][:, 1:], d[:, 4], d[:, 5]])
        error = np.sqrt(np.linalg.inv(Z.T @ Z)[1, 1])
        print(name, len(d), 'hard runs, slope known to within', ' / '.join('%.2f' % (1.98 * error * spread * f) for f in (1, 1.5, 2)), 'for a spread of 1, 1.5 and 2 times the undisturbed runs')


if __name__ == '__main__':
    main(*sys.argv[1:3])
