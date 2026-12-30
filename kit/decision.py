# From a question to a choice: stop it, or let it finish?    python3 decision.py OUT       The advice of questions 1 and 5 as a path.
import sys
def tx(x,y,t,z=16,w=400,f='#16161a',a='start'): return f'<text x="{x:.1f}" y="{y:.1f}" style="font:{w} {z}px system-ui,sans-serif;fill:{f};text-anchor:{a}">{t}</text>'
def box(x,y,w,h,f,lines,c='#16161a',z=15.5): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{f}"/>'+''.join(tx(x+w/2,y+h/2+6+(i-(len(lines)-1)/2)*21,t,z,700 if i==0 else 500,c,'middle') for i,t in enumerate(lines))
def arrow(d,x,y): return f'<path d="{d}" fill="none" stroke="#8a8a96" stroke-width="4" stroke-linecap="round"/><path d="M{x-8} {y-10} L{x} {y} L{x+8} {y-10}" fill="none" stroke="#8a8a96" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
o=tx(16,32,'Stop it, or let it finish? A path to your choice',20.5,700)+box(130,52,300,58,'#24395f',('What does the person need?',),'#fff',18)
for x,l,s in((14,'a reply','now'),(200,'the old work','later is fine'),(386,'both','before going on')): o+=box(x,150,160,56,'#dcebf5',(l,s))+arrow(f'M{280} 112 Q{280} 130 {x+80} 146',x+80,148)
o+=arrow('M94 208 V240',94,244)+arrow('M280 208 V240',280,244)+arrow('M466 208 V240',466,244)
o+=box(14,248,160,74,'#f2b08c',('Stop it','the work starts','again'))+box(200,248,160,74,'#bfe3c8',('Let it finish','or say nothing'))+box(386,248,160,74,'#bfe3c8',('Let it finish','unless it has only','just started'))
o+=arrow('M94 324 V356',94,360)+arrow('M280 324 V356',280,360)+arrow('M466 324 V356',466,360)+box(14,364,532,54,'#f7e8b8',('Count the seconds you have. Which thinking level fits?',),z=17)
o+=arrow('M280 420 V446',280,450)+box(14,454,532,76,'#e4d6f7',('Not in time? Change something, and measure again:','less thinking, a second agent that answers,','notes on the way, or a switch without a model'))
o+=tx(16,554,'The three choices: question 5, measured with one tool and three models.',13.5,400,'#45454d')+tx(16,574,'The last box: ideas, not measured.',13.5,400,'#45454d')
open(sys.argv[1],'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 588" role="img" aria-label="A path: a reply now, stop it; the old work or both, let it finish; then count the seconds, and if it is not in time, change something and measure again"><rect width="560" height="588" fill="#fff"/>{o}</svg>')
