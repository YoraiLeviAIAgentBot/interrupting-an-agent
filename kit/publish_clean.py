"""Makes the copy of the recordings that is published. The files stay as they are; only ids and private values change.

  python3 publish_clean.py FROM TO TABLE.json [BEGINNING-OF-PATH ...]     for example main/opus, to work in parts

- Ids of sessions, messages, requests, tool calls, log lines and background commands are replaced by numbers of the same
  length, the same id always by the same number, wherever it stands: in a field, in the name of a field, in a path, in a text.
  TABLE.json holds the pairs. It is never published; keep it outside of TO.
- The encrypted thinking (the field "signature") is not touched and not searched.
- Then every file is searched for private things: logins, e-mail addresses, folders of a person, addresses in private
  networks, also in the text of a recorded screen and in base64. If there is one, the program stops, says where, and does not
  write that file.
- TO/checksums.tsv lists every file: lines, sha256 of the original, sha256 of the published file. Where a private value was
  replaced, "-" stands for the first sum: with it, somebody could try values until the sum fits.

The variable PRIVATE_VALUES can name a file that is never published, with lines of three kinds:
  replace<TAB>VALUE<TAB>STAND-IN     both of the same length, so that a recorded screen keeps its shape
  stop<TAB>PATTERN                   a regular expression that must not be found, for example your name
  stop-log<TAB>PATTERN               the same for the logs only: on a recorded screen a moving word can look like a name for a moment
"""
import base64, binascii, hashlib, json, os, re, sys

ID = re.compile(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}|(?:(?<![A-Za-z0-9])|(?<=\\[nrt]))(?:toolu|srvtoolu|msg|req)_[A-Za-z0-9]{16,}')
BACKGROUND = re.compile(r'"backgroundTaskId":"(b[a-z0-9]{8})"')
SIGNATURE = re.compile(r'("signature":\s*"[^"]*")')
PRIVATE = {
    'login': r'sk-ant-[\w-]{8,}|gh[pousr]_\w{20,}|github_pat_\w{20,}|(?i:bearer)\s+[\w.-]{20,}|AKIA[0-9A-Z]{16}|eyJ[\w-]{15,}\.eyJ[\w.-]+|xox[abp]-[\w-]{10,}|BEGIN [A-Z ]*PRIVATE KEY',
    'e-mail': r'(?<![A-Za-z0-9_.+-])(?!noreply@anthropic\.com|git@github\.com|[\w.+-]+@example\.)[A-Za-z0-9_.+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}',
    'folder of a person': r'/home/(?!tester\b)[\w.-]+|/Users/[\w.-]+|/dev/shm/',
    'private network': r'\b(?:192\.168|10\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])|100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7]))\.\d{1,3}\.\d{1,3}\b|\b[\w-]+\.ts\.net\b',
    'account': r'(?i)"(?:account_?uuid|organization_?uuid|emailAddress|displayName|organizationName)"\s*:\s*"',
}
PRIVATE = {k: re.compile(v) for k, v in PRIVATE.items()}
BASE64 = re.compile(r'(?<![A-Za-z0-9+/_-])[A-Za-z0-9+/_-]{40,}={0,2}')
ESCAPES = re.compile(r'\x1b\[[0-9;?<>=]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b[()][A-Z0-9]|\x1b[=>78M]')


def views(name, text):
    """The text as it is, without the encrypted thinking; what its base64 says; and what stood on the screen."""
    text = SIGNATURE.sub('', text)
    yield text
    for s in set(BASE64.findall(text)):
        try:
            yield base64.b64decode(s.replace('-', '+').replace('_', '/').rstrip('=') + '=' * (-len(s.rstrip('=')) % 4)).decode('utf-8')
        except (binascii.Error, ValueError):
            pass
    if name.endswith('.cast'):
        yield ESCAPES.sub('', ''.join(e[2] for e in map(json.loads, text.splitlines()[1:]) if e[1] == 'o'))


def main(src, dst, table_file, *folders):
    if os.path.abspath(table_file).startswith(os.path.abspath(dst) + os.sep):
        sys.exit('The table of ids must not lie in the folder that is published.')
    table, swap, forbidden, in_logs, rows = {}, [], dict(PRIVATE), {}, {}
    if os.path.exists(table_file):
        with open(table_file) as f:
            table = json.load(f)
    if os.environ.get('PRIVATE_VALUES'):
        with open(os.environ['PRIVATE_VALUES']) as f:
            for i, line in enumerate(f):
                kind, value, *new = line.rstrip('\n').split('\t')
                if kind == 'replace':
                    swap.append((value, new[0]))
                    forbidden['value in line %d of PRIVATE_VALUES, still there' % (i + 1)] = re.compile(re.escape(value), re.I)
                elif kind in ('stop', 'stop-log'):
                    (forbidden if kind == 'stop' else in_logs)['pattern in line %d of PRIVATE_VALUES' % (i + 1)] = re.compile(value)

    def number(m):
        old = m[0]
        if old not in table:
            n = str(len(table) + 1)
            head = old[:old.index('_') + 1] if '_' in old else '00000000-0000-0000-0000-' if '-' in old else 'b'
            table[old] = head + n.zfill(len(old) - len(head))
        return table[old]

    def keep_table():
        with open(table_file, 'w') as f:
            json.dump(table, f)

    paths = sorted(os.path.relpath(os.path.join(d, f), src) for d, _, files in os.walk(src) for f in files if f not in ('removed.json', 'checksums.tsv', 'README.md'))
    background = []
    for name in paths:
        if folders and not name.startswith(folders):
            continue
        if ID.search(name):
            sys.exit('An id in the name of a file: ' + name)
        with open(os.path.join(src, name), 'rb') as f:
            raw = f.read()
        text = raw.decode('utf-8')
        if name.endswith('.cast'):           # the log beside it says which background commands there were
            beside = os.path.join(src, name[:-5] + '.session.jsonl')
            background = BACKGROUND.findall(open(beside, encoding='utf-8').read()) if os.path.exists(beside) else []
        elif name.endswith('.session.jsonl'):
            background = BACKGROUND.findall(text)
        ids = re.compile('|'.join([ID.pattern] + [r'(?<![A-Za-z0-9])%s(?![A-Za-z0-9])' % b for b in sorted(set(background))])) if background and name.endswith(('.cast', '.jsonl')) else ID
        swapped = False
        parts = SIGNATURE.split(text)        # every second part is a signature
        for i in range(0, len(parts), 2):
            for old, new in swap:
                swapped = swapped or old in parts[i]
                parts[i] = parts[i].replace(old, new)
            parts[i] = ids.sub(number, parts[i])
        text = ''.join(parts)
        for seen in views(name, text):
            for reason, pattern in [*forbidden.items(), *([] if name.endswith('.cast') else in_logs.items())]:
                if pattern.search(seen):
                    keep_table()
                    sys.exit('Stopped, nothing written for this file. Found: %s, in %s' % (reason, name))
        new = text.encode('utf-8')
        os.makedirs(os.path.dirname(os.path.join(dst, name)) or '.', exist_ok=True)
        with open(os.path.join(dst, name), 'wb') as f:
            f.write(new)
        rows[name] = '%s\t%d\t%s\t%s' % (name, raw.count(b'\n'), '-' if swapped else hashlib.sha256(raw).hexdigest(), hashlib.sha256(new).hexdigest())
    keep_table()
    listed = os.path.join(dst, 'checksums.tsv')
    if folders and os.path.exists(listed):   # only some folders were made anew: keep the rows of the others
        with open(listed) as f:
            rows = {**{l.split('\t')[0]: l.rstrip('\n') for l in list(f)[1:]}, **rows}
    with open(listed, 'w') as f:
        f.write('\n'.join(['file\tlines\tsha256 of the original\tsha256 of this file'] + [rows[k] for k in sorted(rows)]) + '\n')
    print(len(rows), 'files listed;', len(table), 'ids so far')


if __name__ == '__main__':
    main(*sys.argv[1:])
