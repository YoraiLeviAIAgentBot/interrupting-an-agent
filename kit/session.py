"""One live Claude Code session inside tmux: start it, type, watch it, interrupt it, read what it said."""
import glob, json, os, re, shutil, subprocess, time, uuid
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = {'opus': 'claude-opus-5-6', 'sonnet': 'claude-sonnet-5-6', 'haiku': 'claude-haiku-5-5'}

NAMES = {'opus': 'Opus 5.6', 'sonnet': 'Sonnet 5.6', 'haiku': 'Haiku 5.5'}


def day(t):
    """'2026-12-29 20:10:29' or seconds since 1970 -> '29 Dec 2026, 20:10'"""
    t = datetime.fromtimestamp(t) if isinstance(t, (int, float)) else datetime.fromisoformat(t)
    return '%d %s' % (t.day, t.strftime('%b %Y, %H:%M'))


def utc(t):
    return datetime.fromtimestamp(t, timezone.utc).isoformat(timespec='milliseconds').replace('+00:00', 'Z')


class Session:
    def __init__(self, folder, model, effort, record=None, size=(110, 34)):
        self.dir, self.name = os.path.abspath(folder), 'it' + uuid.uuid4().hex[:8]
        self.id = str(uuid.uuid4())
        self.record, self.marks = record and os.path.abspath(record), []
        plugin = self.dir + '/plugin'
        if not os.path.isdir(plugin):
            shutil.copytree(HERE + '/plugin', plugin)
        with open(HERE + '/plugin/hooks/register.ts') as f:
            code = f.read()
        with open(plugin + '/hooks/register.ts', 'w') as f:
            f.write(re.sub(r"const BOX = '.*'", "const BOX = '%s/in.txt'" % self.dir, code))
        with open(self.dir + '/say.sh', 'w') as f:   # stands for the voice of the agent
            f.write('echo "spoken: $*"\n')
        os.makedirs(self.dir + '/.claude', exist_ok=True)
        with open(self.dir + '/.claude/settings.json', 'w') as f:
            json.dump({'statusLine': {'type': 'command', 'command': "sh '%s/statusline.sh' %d" % (HERE, size[0])}}, f)
        for f in ('in.txt', 'news.txt'):
            if os.path.exists(self.dir + '/' + f):
                os.remove(self.dir + '/' + f)
        self.tmux('new-session', '-d', '-s', self.name, '-x', str(size[0]), '-y', str(size[1]), '-c', self.dir,
                  'env -u CLAUDECODE -u CLAUDE_CODE_ENTRYPOINT claude --session-id %s --setting-sources project '
                  '--strict-mcp-config --plugin-dir ./plugin --model %s --effort %s '
                  "--allowedTools 'Bash(sh say.sh:*)' 'Bash(sleep:*)' Monitor" % (self.id, MODELS[model], effort))
        self.tmux('set', '-g', 'focus-events', 'on')
        end = time.time() + 30
        while 'interrupt: listening' not in self.screen():
            if 'Yes, I trust this folder' in self.screen():   # asked once per folder; it holds only our test files
                self.key('Down')
                time.sleep(.3)
                if '❯ Yes, I trust' in self.screen():
                    self.key('Enter')
                    time.sleep(1)
            if time.time() > end:
                raise RuntimeError('session did not start:\n' + self.screen()[-800:])
            time.sleep(.5)
        if self.record:                                    # from here on, so the start screen (plan, folder) is not in it
            time.sleep(1)
            lines = self.tmux('capture-pane', '-e', '-p', '-t', self.name).split('\n')[:size[1]]
            hide = next((i for i, l in enumerate(lines) if '─' * 20 in l), 0)
            x, y = self.tmux('display', '-p', '-t', self.name, '#{cursor_x} #{cursor_y}').split()
            with open(self.record + '.first', 'w') as f:
                f.write('\x1b[2J\x1b[H' + '\r\n'.join([''] * hide + lines[hide:]) + '\x1b[%d;%dH' % (int(y) + 1, int(x) + 1))
            self.tmux('pipe-pane', '-o', '-t', self.name, "exec python3 '%s/recorder.py' '%s' %d %d" % (HERE, self.record, *size))
            time.sleep(.5)

    def tmux(self, *a):
        return subprocess.run(['tmux', '-L', 'interrupt', *a], capture_output=True, text=True).stdout

    def screen(self):
        return '\n'.join(l for l in self.tmux('capture-pane', '-p', '-t', self.name).split('\n') if l.strip())

    def key(self, *k):
        self.tmux('send-keys', '-t', self.name, *k)

    def type(self, text, enter=True):
        self.key('-l', '--', text)
        time.sleep(.4)
        if enter:
            self.key('Enter')

    def rows(self):
        """The saved conversation: (time, user|assistant, content blocks)."""
        out = []
        for f in glob.glob(os.path.expanduser('~/.claude/projects/*/') + self.id + '.jsonl'):
            for line in open(f):
                try:
                    j = json.loads(line)
                except ValueError:
                    continue                            # the last line may be half written
                if out and (j.get('attachment') or {}).get('type') == 'queued_command':      # words handed over in the middle of a turn, together with the tool result before them
                    p = j['attachment'].get('prompt')
                    out.append((out[-1][0], 'user', [{'type': 'text', 'text': p if isinstance(p, str) else json.dumps(p, ensure_ascii=False)}]))
                    continue
                if j.get('type') in ('user', 'assistant') and j.get('timestamp'):
                    c = j['message']['content']
                    t = datetime.fromisoformat(j['timestamp'].replace('Z', '+00:00')).timestamp()
                    out.append((t, j['type'], [{'type': 'text', 'text': c}] if isinstance(c, str) else c))
        return out

    def api_error(self):
        for f in glob.glob(os.path.expanduser('~/.claude/projects/*/') + self.id + '.jsonl'):
            with open(f) as g:
                if '"isApiErrorMessage":true' in g.read().replace('": ', '":'):
                    return 'API error in the session log'
        return None

    def requests(self):
        """The moments at which Claude Code sent a request to the model."""
        out = []
        for f in glob.glob(os.path.expanduser('~/.claude/projects/*/') + self.id + '.jsonl'):
            for line in open(f):
                if '"api-request"' in line:
                    try:
                        j = json.loads(line)
                    except ValueError:
                        continue
                    if j.get('type') == 'api-request' and j.get('timestamp'):
                        out.append(datetime.fromisoformat(j['timestamp'].replace('Z', '+00:00')).timestamp())
        return sorted(out)

    def idle(self):
        x = self.screen()
        return 'esc to interrupt' not in x[-700:] and bool(re.search(r'for \d+[ms][^\n]* · done \d', x[-1500:]))

    def seconds(self, task):
        """The seconds counter on the screen for the running task, or None."""
        m = re.search(r'\((\d+)s', self.screen().split('❯ ' + task[:8])[-1])
        return int(m[1]) if m else None

    def interrupt(self, way, words):
        """Hands the words over; returns when this began (the first key or file) and when it was finished."""
        begin = time.time()
        self.mark('interrupted: ' + way)
        if way == 'key':                                # message, Enter, then Ctrl+X Ctrl+S = "now"
            self.type(words)
            time.sleep(.25)
            self.key('C-x')
            time.sleep(.05)
            self.key('C-s')
        elif way == 'escape':
            self.key('Escape')
            time.sleep(.8)
            self.type(' ' + words)
        elif way == 'enter':
            self.type(words)
        elif way in ('plugin', 'plugin-gentle'):
            with open(self.dir + '/in.tmp', 'w') as f:
                f.write(('now|' if way == 'plugin' else 'next|') + words)
            os.rename(self.dir + '/in.tmp', self.dir + '/in.txt')
        elif way == 'monitor':
            with open(self.dir + '/news.txt', 'a') as f:
                f.write(words + '\n')
        else:
            raise ValueError(way)
        return begin, time.time()

    def save_log(self):
        """Puts the session log, exactly as Claude Code wrote it, next to the recording. clean.py removes private values later."""
        for f in glob.glob(os.path.expanduser('~/.claude/projects/*/') + self.id + '.jsonl'):
            if self.record:
                shutil.copy(f, self.record[:-5] + '.session.jsonl')

    def mark(self, label):
        self.marks.append((time.time(), label))

    def close(self):
        self.tmux('kill-session', '-t', self.name)
        self.save_log()
        if self.record and os.path.exists(self.record):  # put the markers into the recording
            time.sleep(.5)
            with open(self.record) as f:
                head, *events = f.read().splitlines()
            start = json.loads(head)['x_start']
            events = [json.loads(e) for e in events] + [[round(t - start, 4), 'm', label] for t, label in self.marks]
            with open(self.record, 'w') as f:
                f.write('\n'.join([head] + [json.dumps(e) for e in sorted(events, key=lambda e: e[0])]) + '\n')
