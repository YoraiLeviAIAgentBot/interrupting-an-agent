"""Copies recordings and session logs and replaces private values, nothing else. Every line stays where it was.

  python3 clean.py FROM TO

A value is replaced by a mark of what it was, for example [removed: email]. TO/removed.json counts every replacement.
"""
import collections, json, os, re, sys

KEEP = re.compile(r'(noreply@anthropic\.com|git@github\.com|[\w.+-]+@example\.\w+)$')
RULES = (
    ('email', re.compile(r'[A-Za-z0-9_.+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}')),
    ('login', re.compile(r'sk-ant-[\w-]+')),
    ('home folder', re.compile(r'(?<=/home/)(?!tester\b)[\w.-]+|(?<=/Users/)[\w.-]+')),
    ('subscription', re.compile(r'Claude (?:Ultra|Max|Pro|Team|Enterprise)(?= *(?:\\r|\\u001b|\\n|"))')),
)
# fields whose value names a person; the value is then replaced everywhere in the same file
FIELDS = {'accountUuid': 'account id', 'organizationUuid': 'organisation id', 'account': 'account id'}
# more values to replace, one "kind<TAB>value" on each line of this file, which is never published
EXTRA = os.environ.get('CLEAN_VALUES')


def named(text):
    """The values of FIELDS in one session log."""
    found = {}

    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k in FIELDS and isinstance(v, str) and len(v) > 7:
                    found[v] = FIELDS[k]
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    for line in text.splitlines():
        try:
            walk(json.loads(line))
        except ValueError:
            pass
    return [(kind, re.compile(re.escape(v))) for v, kind in found.items()]


def main(src, dst):
    rules, count = list(RULES), collections.Counter()
    if EXTRA:
        with open(EXTRA) as f:
            rules += [(k, re.compile(re.escape(v), re.I)) for k, v in (l.rstrip('\n').split('\t') for l in f if '\t' in l)]
    for folder, _, files in os.walk(src):
        for name in files:
            with open(os.path.join(folder, name), encoding='utf-8') as f:
                text = f.read()
            for kind, rule in (named(text) if name.endswith('.jsonl') else []) + rules:
                def put(m):
                    if kind == 'email' and KEEP.search(m[0]):
                        return m[0]
                    count[kind] += 1
                    return '[removed: %s]' % kind
                text = rule.sub(put, text)
            for n, line in enumerate(text.splitlines()):
                if line and name.endswith(('.jsonl', '.cast')):
                    try:
                        json.loads(line)
                    except ValueError:
                        sys.exit('%s line %d is no longer readable' % (name, n + 1))
            to = os.path.join(dst, os.path.relpath(folder, src))
            os.makedirs(to, exist_ok=True)
            with open(os.path.join(to, name), 'w', encoding='utf-8') as f:
                f.write(text)
    with open(os.path.join(dst, 'removed.json'), 'w') as f:
        json.dump(dict(count), f, indent=1)
    print('replaced:', dict(count) or 'nothing')
    print('looked for:', ', '.join(dict.fromkeys([*FIELDS.values(), *(k for k, _ in rules)])))
    print('It cannot find a name it does not know. Read one log yourself before you share.')


if __name__ == '__main__':
    main(*sys.argv[1:3])
