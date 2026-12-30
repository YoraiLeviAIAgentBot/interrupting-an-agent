"""How much thinking fits into my time budget? A page to play with; it needs no network.

  python3 budget.py ../results/main.jsonl ../gallery/time-budget.html

Plugin, key and Escape: the runs made with that way in, as measured (5 for each model, level and sentence).
An own implementation only needs one number, its delivery: it is added to the model's own time in all 15 runs.
Asked for after the results were seen; not part of plan.md.
"""
import json, os, sys
from analysis import LEVELS, MODELS, SENTENCES, WAYS, first, median


def snippet(src):
    rows = [r for r in map(json.loads, open(src)) if 'right' in r and r.get('request_after') is not None and (r['silent'] or first(r) >= r['request_after'])]
    data = {'way': {w: round(median([r['request_after'] for r in rows if r['way'] == w]), 2) for w in WAYS},
            'runs': {m: {l: {s: [[None if r['silent'] else round(first(r) - r['request_after'], 2), int(r['right'] is True), r['way'], None if r['silent'] else first(r)]
                                 for r in rows if (r['model'], r['level'], r['sentence']) == (m, l, s)] for s in SENTENCES} for l in LEVELS} for m in MODELS}}
    with open(os.path.dirname(os.path.abspath(__file__)) + '/budget.html') as f:
        return f.read().replace('/*DATA*/null', json.dumps(data, separators=(',', ':')))


if __name__ == '__main__':
    with open(sys.argv[2], 'w') as f:
        f.write('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Time budget</title>'
                '<style>html{background:#f6f6f8}body{max-width:1280px;margin:auto;padding:18px;font:18px system-ui,sans-serif;color:#16161a}</style>'
                '<h1>How much thinking fits into my time budget?</h1>' + snippet(sys.argv[1]))
