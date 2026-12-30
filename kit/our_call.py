# The scene that is real: one person and three agents on one voice line.    python3 our_call.py OUT       A drawing, not a measurement.
import sys
G,S,K,O,B,R='#0b6b3a','#55555f','#d9d9e0','#f2b08c','#1f5fbf','#c2410c'
def tx(x,y,t,z=16,w=400,f='#16161a',a='start'): return f'<text x="{x:.1f}" y="{y:.1f}" style="font:{w} {z}px system-ui,sans-serif;fill:{f};text-anchor:{a}">{t}</text>'
def bar(x,w,y,f,t='',c='#16161a',more=''): return f'<rect x="{x}" y="{y}" width="{w}" height="26" rx="3" fill="{f}" {more}/>'+(tx(x+w/2,y+18,t,14,600,c,'middle') if t else '')
def said(x,w,y,t): return f'<rect x="{x}" y="{y}" width="{w}" height="26" rx="8" fill="#fff" stroke="{B}" stroke-width="2"/>'+tx(x+w/2,y+18,t,14,600,a='middle')
o=tx(16,30,'One person, three agents, one voice line',21,700)+tx(16,55,'While an agent thinks, it does not hear, unless something stops it.',14.5)
def panel(y,title,verdict,colour,rows,cut):
    b=f'<rect x="6" y="{y}" width="548" height="236" rx="8" fill="#f7f7f9"/>'+tx(16,y+26,title,18,700); q=y+48
    for name,draw in rows: b+=tx(16,q+18,name,14.5,700 if name=='You' else 400)+draw(q); q+=36
    return b+f'<path d="M{cut} {y+44} V{y+194}" stroke="#16161a" stroke-width="3"/>'+tx(16,y+222,verdict,14.5,700,colour)
o+=panel(70,'Today','You say it twice, and two of them answer at once.',R,(('You',lambda q:said(214,118,q,'“Wait …”')+said(372,118,q,'“Wait!”')),('Agent 1',lambda q:bar(90,320,q,K,'thinks: does not hear')+bar(414,126,q,O,'speaks')),('Agent 2',lambda q:bar(150,250,q,K,'thinks: does not hear')+bar(414,126,q,O,'speaks')),('Agent 3',lambda q:bar(90,450,q,'#fff','hears it, and leaves the answer to the others',S,'stroke="#a9a9b3"'))),214)
o+=panel(316,'One idea to test','Whoever talks does no long work: somebody always hears.',G,(('You',lambda q:said(214,118,q,'“Wait …”')),('Talks',lambda q:bar(90,120,q,'#fff','listens',S,'stroke="#a9a9b3"')+bar(346,130,q,O,'answers')),('Helper 1',lambda q:bar(90,450,q,K,'thinks on')),('Helper 2',lambda q:bar(150,390,q,K,'thinks on'))),214)
o+=tx(16,572,'A drawing of our own calls, not a measurement.',13.5,400,'#45454d')+tx(16,591,'This report was discussed that way.',13.5,400,'#45454d'); H=604
open(sys.argv[1],'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 {H}" role="img" aria-label="One person and three agents on one voice line. Today: the person says wait twice, and two agents answer at once. One idea to test: the one who talks does no long work"><rect width="560" height="{H}" fill="#fff"/>{o}</svg>')
