"""Three live runs, one for each way that interrupts, put next to each other on one clock.

  python3 side_by_side.py            makes the three runs, then the common recording
  python3 side_by_side.py --compose  only the common recording
"""
import codecs, fcntl, json, os, pty, select, struct, subprocess, sys, tempfile, termios, time
from matrix import one
from session import HERE

OUT = os.path.dirname(HERE) + '/recordings/side-by-side'
WAYS = (('key', 'Steering: send now'), ('escape', 'Escape, then send'), ('plugin', 'Plugin: hard'))
COLS, ROWS, MODEL, LEVEL = 62, 34, 'opus', 'medium'


def runs():
    os.makedirs(OUT, exist_ok=True)
    folder = tempfile.gettempdir() + '/interrupt-test/side'
    os.makedirs(folder, exist_ok=True)
    for way, _ in WAYS:
        r = one(folder, MODEL, LEVEL, way, 'leave', 'The user', '%s/%s.cast' % (OUT, way), size=(COLS, ROWS))
        with open('%s/%s.json' % (OUT, way), 'w') as f:
            json.dump(r, f, indent=1)
        print(way, r.get('first'), r.get('right'), flush=True)


def compose():
    t = lambda *a: subprocess.run(['tmux', '-L', 'side', *a], check=True)
    at, w, h = time.time() + 4, 3 * COLS + 2, ROWS + 1
    for i, (way, head) in enumerate(WAYS):
        with open('%s/%s.json' % (OUT, way)) as f:
            r = json.load(f)
        cmd = "python3 '%s/play.py' '%s/%s.cast' --before 4 --stop 7 --at %f --title '%s' --answer %s" % (HERE, OUT, way, at, head, r['first'])
        if i == 0:
            t('-f', '/dev/null', 'new-session', '-d', '-s', 's', '-x', str(w), '-y', str(h), cmd)
            t('set', '-g', 'status', 'off')
            t('set', '-g', 'pane-border-status', 'top')
            t('set', '-g', 'pane-border-format', ' #{pane_title} ')
        else:
            t('split-window', '-h', '-t', 's', cmd)
    t('select-layout', '-t', 's', 'even-horizontal')
    pid, fd = pty.fork()
    if pid == 0:
        os.environ['TERM'] = 'xterm-256color'
        os.environ.pop('TMUX', None)
        os.execvp('tmux', ['tmux', '-L', 'side', 'attach', '-t', 's'])
    fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack('HHHH', h, w, 0, 0))
    decode, events = codecs.getincrementaldecoder('utf-8')('replace').decode, []
    while time.time() < at + 13:
        if select.select([fd], [], [], .2)[0]:
            try:
                events.append([time.time(), 'o', decode(os.read(fd, 65536))])
            except OSError:
                break
    subprocess.run(['tmux', '-L', 'side', 'kill-server'])
    zero = at - .5                                       # everything before is the building up of the screen
    with open(OUT + '/side-by-side.cast', 'w') as f:
        f.write(json.dumps({'version': 2, 'width': w, 'height': h}) + '\n')
        for a, k, d in events:
            f.write(json.dumps([round(max(0, a - zero), 4), k, d]) + '\n')


if __name__ == '__main__':
    if '--compose' not in sys.argv:
        runs()
    compose()
