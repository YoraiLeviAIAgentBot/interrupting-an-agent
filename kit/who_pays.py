"""One still picture: who pays for an interruption?   python3 who_pays.py ../results ../gallery/who-pays.svg

Left: seconds you wait for the first word. Right: seconds by which the work is finished later. The numbers come from costs.py.

  python3 who_pays.py bars.json ../gallery/who-pays.svg         after the big round: every bar from bars.py, cut in at half of the task
"""
import json, random, sys
import costs

BLUE, RED = '#1f5fbf', '#c2410c'


def invented(D):
    """How the picture will look after the big run. Numbers that we have are shaken a little; the others are made up."""
    rng = random.Random(7)
    for (m, l, w), r in D.items():
        r['later'] = (.4 if r['how'] == 'estimated' else r['later'] or 5 + 4 * costs.LEVELS.index(l) * (1 if m == 'haiku' else .8)) * rng.uniform(.9, 1.1)
        r['wait'], r['how'], r['range'] = r['wait'] * rng.uniform(.85, 1.15), 'measured', .4 if m == 'haiku' else .2
        r['wide'] = 3.5 if m == 'haiku' else 2.6                 # seconds: 'finished later' is a difference of two times
    return D


def real(source):
    told = json.load(open(source))
    return {(m, l, w): dict(how='measured', why='', wait=told[k]['wait'][0], later=told[k]['later'][0], blue=told[k]['wait'], red=told[k]['later'], missing=told[k]['runs'] - told[k]['finished'], runs=told[k]['runs'])
            for m in ('opus', 'sonnet', 'haiku') for l in costs.LEVELS for w, k in (('plugin', '%s %s hard' % (m, l)), ('enter', '%s %s soft' % (m, l)))}


def main(d, out, made_up=None):
    final = d.endswith('.json')
    D = real(d) if final else invented(costs.numbers(d)) if made_up else costs.numbers(d)
    for r in D.values():                                      # the thin lines
        if 'range' in r:
            r['blue'], r['red'] = [r['wait'], r['wait'] * (1 - r['range']), r['wait'] * (1 + r['range'])], [r['later'], r['later'] - r['wide'], r['later'] + r['wide']]
    t = lambda x, y, s, size=16, more='': '<text x="%.1f" y="%.1f" font-size="%d" %s>%s</text>' % (x, y, size, more, s)
    B, MID, END, SOFT = 'font-weight="700"', 'text-anchor="middle"', 'text-anchor="end"', 'fill="#45454d"'
    LEFT, RIGHT, S, TOP, FAR = (580, 850, 7.2, 70, 66) if final else (580, 850, 10.0, 44, 42)       # the big round: one scale on both sides, nothing cut off
    o = [t(20, 42, 'Somebody always pays: you, or the work', 29, B),
         t(20, 74, ('You cut in at half of the task and ask something. ' if made_up or final else 'You cut in after four seconds of thinking and ask something. ') + 'Every pair of lines is one model at one thinking level.', 17),
         t(LEFT, 118, 'YOU WAIT', 21, END + ' ' + B + ' fill="%s"' % BLUE), t(RIGHT, 118, 'THE WORK IS FINISHED LATER', 21, B + ' fill="%s"' % RED),
         t(LEFT, 140, 'seconds until the first word', 15, END + ' ' + SOFT), t(RIGHT, 140, 'seconds more than without you', 15, SOFT)]
    if made_up:
        o += ['<rect x="1090" y="14" width="290" height="40" rx="8" fill="%s"/>' % RED, t(1235, 41, 'INVENTED NUMBERS', 21, MID + ' fill="#fff" ' + B)]
    y = 172
    for m, name in (('opus', 'Opus'), ('sonnet', 'Sonnet'), ('haiku', 'Haiku')):
        o += ['<path d="M20 %dH1380" stroke="#16161a" stroke-width="2"/>' % (y - 12), t(20, y + 14, name, 22, B) if final else t((LEFT + RIGHT) / 2, y + 14, name, 22, MID + ' ' + B)]
        if final and m == 'haiku':
            o.append(t(110, y + 13, 'Rough: Haiku’s times jump about. Don’t plan with these seconds.', 16, B + ' fill="%s"' % RED))
        y += 28
        for l in costs.LEVELS:
            hard, soft = D[m, l, 'plugin'], D[m, l, 'enter']
            o.append('<rect x="20" y="%d" width="1360" height="46" fill="#f6f6f8"/>' % (y - 2))
            for k, (r, word) in enumerate(((hard, 'stop it'), (soft, 'let it finish'))):
                yy = y + k * 22
                est = r['how'] == 'estimated'
                w = min(r['wait'], TOP) * S
                o += ['<rect x="%.1f" y="%d" width="%.1f" height="17" rx="3" fill="%s"/>' % (LEFT - w, yy, w, 'url(#b)' if est else BLUE),
                      t(max(LEFT - (min(r['blue'][2], TOP + 6) if 'blue' in r and r['wait'] <= TOP else min(r['wait'], TOP)) * S - 8, 78), yy + 14, ('about %.0f s' if est else '%.1f s') % r['wait'], 15, END + ' ' + B),
                      t(RIGHT - 8, yy + 14, word, 15, END)]
                if 'blue' in r:                           # the thin line: how far the true value may lie away
                    a, b = r['blue'][1] * S, min(r['blue'][2], TOP + 6) * S
                    r['wait'] <= TOP and o.append('<path d="M%.1f %dH%.1f" stroke="#16161a" stroke-width="2.5"/>' % (LEFT - b, yy + 9, LEFT - a))
                    a, b = max(r['red'][1], 0) * S, min(r['red'][2], FAR) * S
                if r['wait'] > TOP:                       # a break: this bar is longer than drawn
                    o.append('<path d="M%.1f %dl9 -23h7l-9 23z" fill="#f6f6f8"/>' % (LEFT - w + 30, yy + 20))
                if r['later'] is None:
                    o.append(t(RIGHT + 6, yy + 14, '? ' + r['why'], 15, SOFT))
                elif est:
                    o.append(t(RIGHT + 6, yy + 14, 'nothing, we assume', 15, SOFT))
                else:
                    o += ['<rect x="%d" y="%d" width="%.1f" height="17" rx="3" fill="%s"/>' % (RIGHT, yy, min(max(r['later'], 0), FAR) * S, RED if 'red' not in r or r['red'][1] > 0 else '#f0b79f'), t(RIGHT + min(max(r['red'][2] if 'red' in r else r['later'], .3), FAR) * S + 8, yy + 14, ('%.1f s' % r['later'] + (' *' if final and m == 'sonnet' and l in ('xhigh', 'max') else '') if 'red' not in r or r['red'][1] > 0 else 'not clearly later (likely under %d s)' % max(int(r['red'][2]) + 1, 1)) + ('; %d of %d no right result' % (r['missing'], r['runs']) if r.get('missing') else ''), 15, B if 'red' not in r or r['red'][1] > 0 else SOFT)]
                    if 'red' in r:
                        o.append('<path d="M%.1f %dH%.1f" stroke="#16161a" stroke-width="2.5"/>' % (RIGHT + a, yy + 9, RIGHT + b))
            o.append(t(LEFT + 14, y + 26, l, 18, B))
            y += 52
        y += 18
    if made_up:
        o += [t(20, y + 8, 'So the picture will look after the big run: no stripes, no question marks, and a thin black line on every bar.', 17, B), t(20, y + 32, 'The line shows how far the true value may lie away. The red bars are rougher: each is a difference of two times.', 17, B)]
    elif final:
        h, s = D['opus', 'medium', 'plugin'], D['opus', 'medium', 'enter']
        o += [t(20, y + 8, 'How to read it: Opus at medium. Stop it, and you wait %.1f seconds, and the work is finished about %.0f seconds later. Let it finish: %.1f seconds.' % (h['wait'], h['later'], s['wait']), 17, B),
              t(20, y + 34, 'The thin black line shows how far the true value may lie away (95 %). The red bars are rougher: each is a difference of two times. Pale red: may just as well be zero.', 15, SOFT),
              t(20, y + 56, '“No right result”: gave the task up (12 runs), or calculated wrongly (1 run). The seconds beside it count only the others.', 15, SOFT),
              t(20, y + 78, 'Stop it = Plugin: hard, Steering: send now, and Escape, then send. Let it finish = Steering, Plugin: gentle, and Monitor. Three tasks.', 15, SOFT),
              t(20, y + 104, '* Probably 3 to 10 seconds too long. At these two levels Sonnet also took longer than our “usual time” when nobody stopped it.', 17, B)]
    else:
        o += [t(20, y + 8, 'How to read it: Opus at medium. Stop it, and you wait %.1f seconds, but the work is finished %.1f seconds later.' % (D['opus', 'medium', 'plugin']['wait'], D['opus', 'medium', 'plugin']['later']), 17, B),
          t(20, y + 32, 'Let it finish, and you wait about %.0f seconds, and the work should lose nothing.' % D['opus', 'medium', 'enter']['wait'], 17, B),
          t(20, y + 62, 'Solid: measured, middle of five runs. Striped: estimated. The soft ways ran only with Opus at medium, cut in after six seconds: 5.6 to 6.2 s. Very long bars are cut off.', 15, SOFT),
          t(20, y + 84, 'Stop it: Plugin: hard. The two other hard ways take about one second longer. Let it finish: Steering; Plugin: gentle and the Monitor are about the same.', 15, SOFT)]
    open(out, 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 %d" font-family="system-ui, sans-serif" fill="#16161a"><defs><pattern id="b" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="8" height="8" fill="#dbe7fa"/><rect width="4" height="8" fill="#7ea6e3"/></pattern></defs><rect width="100%%" height="100%%" fill="#fff"/>%s</svg>' % (y + 124, '\n'.join(o)))


if __name__ == '__main__':
    main(*sys.argv[1:4])
