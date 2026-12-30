"""Three pictures of the plan: python3 plan_pictures.py ../plan-design-2.json ../gallery

plan-design-2.json holds the 360 chosen combinations as [model, level, way, moment, text, question, task] numbers.
"""
import json, sys

T = lambda x, y, s, size=17, more='': '<text x="%.1f" y="%.1f" font-size="%d" %s>%s</text>' % (x, y, size, more, s)
B, MID, END, SOFT = 'font-weight="700"', 'text-anchor="middle"', 'text-anchor="end"', 'fill="#45454d"'
MODELS, LEVELS = ('Opus', 'Sonnet', 'Haiku'), ('low', 'medium', 'high', 'xhigh', 'max')
WAYS = ('Plugin: hard', 'Steering: send now', 'Escape, then send', 'Steering', 'Plugin: gentle', 'Monitor')
BLUE, ORANGE, GREEN = '#1f5fbf', '#b85c00', '#1d7a3e'


def save(name, w, h, body):
    open(name, 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" font-family="system-ui, sans-serif" fill="#16161a"><rect width="100%%" height="100%%" fill="#fff"/>%s</svg>' % (w, h, '\n'.join(body)))


def chosen(design, out):
    done = {tuple(d[:6]) for d in design}
    o = [T(20, 40, '4,320 combinations are possible. 360 of them ran.', 27, B),
         T(20, 72, 'Every small square stands for three combinations, one for each task. Filled: the program chose one of the three. 360 are filled; each ran once.')]
    X = lambda w, k: 170 + w * 202 + k * 12 + 2 * (k // 4)
    y = 150
    o += [T(170, 104, 'these stop the thought', 17, B + ' fill="%s"' % BLUE), T(776, 104, 'these let it finish', 17, B + ' fill="%s"' % ORANGE)]
    o += [T(X(w, 0), 132, n, 16, B) for w, n in enumerate(WAYS)]
    for m in range(3):
        for l in range(5):
            o.append(T(156, y + 12, ('%s  %s' % (MODELS[m], LEVELS[l])), 16, END + (' ' + B if l == 0 else '')))
            for w in range(6):
                for k in range(16):
                    on = (m, l, w, k // 4, k % 4 // 2, k % 2) in done
                    o.append('<rect x="%d" y="%d" width="10" height="14" rx="2" fill="%s"/>' % (X(w, k), y, (BLUE if w < 3 else ORANGE) if on else '#e6e6ec'))
            y += 21
        y += 14
    o += [T(20, y + 22, 'Under each way: four groups, for the four moments (after 1/8, 1/4, 1/2 and 3/4 of the task). In each group four squares:', 16, SOFT),
          T(20, y + 46, 'with or without the note around the words, and a question about the work or another one.', 16, SOFT),
          T(20, y + 80, 'How to read it: no square ran more than once, and most never ran. But every row, every way and every moment has many.', 17, B)]
    save(out + '/plan-chosen.svg', 1400, y + 104, o)


def decide(out):
    o = [T(20, 40, 'How to see whether the thread is lost', 27, B),
         T(20, 72, 'Example: a sum that takes 40 seconds when nobody cuts in. This is a drawing of what could come out, not a result.')]
    for left, name, col, vals, line in ((90, 'If the thread is LOST', '#c2410c', (40, 40, 40, 40), 'It always needs the whole 40 seconds again.'), (770, 'If the thread is KEPT', GREEN, (35, 30, 20, 10), 'The later we cut in, the less is left to do.')):
        o.append(T(left, 124, name, 22, B + ' fill="%s"' % col))
        for s in (0, 10, 20, 30, 40):
            o += ['<path d="M%d %dH%d" stroke="#e2e2e8"/>' % (left, 420 - s * 6, left + 520), T(left - 10, 426 - s * 6, s, 15, END + ' ' + SOFT)]
        for i, (v, c) in enumerate(zip(vals, ('5 s', '10 s', '20 s', '30 s'))):
            x = left + 30 + i * 125
            o += ['<rect x="%d" y="%d" width="80" height="%d" fill="%s" opacity=".3"/>' % (x, 420 - v * 6, v * 6, col), '<path d="M%d %dh80" stroke="%s" stroke-width="5"/>' % (x, 420 - v * 6, col), T(x + 40, 412 - v * 6, '%d s' % v, 18, MID + ' ' + B), T(x + 40, 446, c, 17, MID)]
        o += [T(left + 260, 474, 'cut in after … of calculating', 16, MID + ' ' + SOFT), T(left, 512, line, 19, B)]
    o += [T(20, 556, 'Height of a bar: seconds from cutting in to the final number of the sum. The answer to the question adds a few seconds to every bar; it doesn’t change the shape.', 16, SOFT),
          T(20, 582, 'One bar alone can’t show whether the bars are flat or falling. So we cut in at several moments.', 16, SOFT)]
    save(out + '/plan-kept-or-lost.svg', 1400, 606, o)


def rounds(out):
    o = [T(20, 40, 'Four rounds, and one stop in between', 27, B)]
    R = (('1', 'Test runs', 96, 'Does everything work? Do tasks', 'and wordings differ much?', BLUE), ('2', 'Nobody cuts in', 90, 'How long is a whole sum? Then', 'we know where a quarter of it is.', BLUE),
         ('3', 'Main round', 375, '360 chosen combinations, and', '15 more where nobody cuts in.', GREEN), ('4', 'Is the formula right?', 40, '20 combinations that never ran,', 'twice each.', GREEN))
    for i, (n, name, runs, a, b, c) in enumerate(R):
        x = 20 + i * 325 + (60 if i > 1 else 0)
        o += ['<rect x="%d" y="70" width="300" height="190" rx="12" fill="none" stroke="%s" stroke-width="3"/>' % (x, c), T(x + 16, 104, '%s. %s' % (n, name), 21, B), T(x + 16, 162, '%d runs' % runs, 34, B + ' fill="%s"' % c), T(x + 16, 204, a, 16), T(x + 16, 230, b, 16)]
    o += ['<path d="M677 60V290" stroke="#c2410c" stroke-width="5"/>', T(677, 320, 'STOP: we check these runs', 19, MID + ' ' + B + ' fill="#c2410c"'), T(677, 346, 'The big run starts only if they pass the rules.', 16, MID + ' ' + SOFT)]
    save(out + '/plan-rounds.svg', 1400, 370, o)


if __name__ == '__main__':
    chosen(json.load(open(sys.argv[1])), sys.argv[2]); decide(sys.argv[2]); rounds(sys.argv[2])
