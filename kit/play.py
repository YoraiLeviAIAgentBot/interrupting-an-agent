"""Plays a recording in this terminal: python3 play.py FILE.cast  (asciinema play FILE.cast does the same, and more)"""
import argparse, json, re, sys, time

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('file')
p.add_argument('--before', type=float, help='begin so many seconds before the interruption')
p.add_argument('--at', type=float, default=0, help='wait for this moment (seconds since 1970) before playing on')
p.add_argument('--title', help='show a running clock in the title, beginning at the interruption')
p.add_argument('--label', help='a line at the top of the picture: model, level, date')
p.add_argument('--answer', type=float, help='the clock stops here')
p.add_argument('--stop', type=float, default=1e9, help='end so many seconds after the interruption')
a = p.parse_args()
with open(a.file) as f:
    next(f)
    events = [json.loads(line) for line in f]
if a.title:                                              # the session's own title would overwrite our clock
    events = [[t, k, re.sub(r'\x1b\][012];[^\x07\x1b]*(\x07|\x1b\\\\)', '', d)] for t, k, d in events]
cut = next((t for t, kind, _ in events if kind == 'm'), 0)
begin = cut - a.before if a.before is not None else 0
out = lambda s: (sys.stdout.write(s), sys.stdout.flush())


def title(now):
    if a.label:
        out('\x1b7\x1b[1;1H\x1b[0;1m %s \x1b[0m\x1b8' % a.label)
    if a.title:
        t = now - cut
        done = a.answer is not None and t >= a.answer
        out('\x1b]2;%s: %s\x07' % (a.title, 'interrupted in a moment' if t < 0 else 'first word after %.1f s' % a.answer if done else '%.1f s' % t))


for t, kind, data in events:
    if kind == 'o' and t < begin:
        out(data)
title(begin)
time.sleep(max(0, a.at - time.time()))
start = time.time()
for t, kind, data in events:
    if t < begin or t > cut + a.stop:
        continue
    while time.time() - start < t - begin:
        time.sleep(min(.1, max(.001, t - begin - (time.time() - start))))
        title(begin + time.time() - start)
    if kind == 'o':
        out(data)
time.sleep(3)
