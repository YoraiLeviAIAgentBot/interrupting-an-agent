"""Which runs were for what? One picture: python3 road.py ../gallery/road.svg"""
import sys
t = lambda x, y, s, size=17, more='': '<text x="%.1f" y="%.1f" font-size="%d" %s>%s</text>' % (x, y, size, more, s)
B, SOFT = 'font-weight="700"', 'fill="#45454d"'
STEPS = (
    ('DONE', '#45454d', '#f0f0f4', 'The first study', '645 runs', ('One task, always cut in', 'at about the same moment.'), ('The first picture:', 'some bars measured, many', 'only estimated or empty.')),
    ('DONE', '#45454d', '#f0f0f4', 'Test runs', '96, and 10 to try', ('Is our way of', 'measuring right?'), ('No bar in the picture. But', 'four faults found, and how', 'many runs we need.')),
    ('DONE', '#45454d', '#f0f0f4', 'Nobody cuts in', '3 to try, and 90', ('How long does each task', 'take with the new start?'), ('The measure for “finished', 'later”, and where a quarter', 'and a half of a task are.')),
    ('DONE', '#1d7a3e', '#e6f3e9', 'The big run', '360 runs', ('All models, levels, ways in;', 'three tasks, four moments.'), ('Every bar, from real runs.', 'Your wait: right to 16 to 22 %.', '“Finished later”: rougher.')))
o = [t(20, 42, 'Which runs were for what?', 29, B)]
for i, (state, c, bg, name, runs, what, gives) in enumerate(STEPS):
    x = 20 + i * 345
    o += ['<rect x="%d" y="66" width="318" height="330" rx="12" fill="%s" stroke="%s" stroke-width="3"/>' % (x, bg, c), t(x + 18, 98, state, 16, B + ' fill="%s"' % c), t(x + 18, 130, name, 22, B), t(x + 18, 166, runs, 22, 'fill="%s" ' % c + B)]
    o += [t(x + 18, 202 + 24 * k, s, 16) for k, s in enumerate(what)] + ['<path d="M%d 246h282" stroke="%s"/>' % (x + 18, c), t(x + 18, 276, 'What it gives', 15, SOFT)] + [t(x + 18, 304 + 26 * k, s, 16, B) for k, s in enumerate(gives)]
    if i < 3:
        o.append('<path d="M%d 224l14 10l-14 10z" fill="#16161a"/>' % (x + 325))
o.append(t(20, 430, 'Test runs are like checking a scale before weighing: their numbers don’t go into the result.', 18, B))
open(sys.argv[1], 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 450" font-family="system-ui, sans-serif" fill="#16161a"><rect width="100%%" height="100%%" fill="#fff"/>%s</svg>' % '\n'.join(o))
