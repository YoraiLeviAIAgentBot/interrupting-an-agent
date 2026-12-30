# The first picture of the report: one interruption on one line of time. Numbers from results/bars.json.
import json,sys
B=json.load(open(sys.argv[1])); h,s=B['opus medium hard'],B['opus medium soft']; u=h['usual']; c=u/2
w1,l1,w2=h['wait'][0],h['later'][0],s['wait'][0]
X0,W=16,528; X=lambda t:X0+t/24*W
def tx(x,y,t,z=17,w=400,f='#16161a',a='start'): return f'<text x="{x:.0f}" y="{y}" style="font:{w} {z}px system-ui,sans-serif;fill:{f};text-anchor:{a}">{t}</text>'
def bar(a,b,y,f,t='',tc='#16161a',st='none',d='',hh=38): return f'<rect x="{X(a):.0f}" y="{y}" width="{X(b)-X(a):.0f}" height="{hh}" rx="5" fill="{f}" stroke="{st}" stroke-width="2" {d}/>'+(tx((X(a)+X(b))/2,y+25,t,16,600,tc,'middle') if t else '')
def flag(t,y,s,f,a='middle'): return f'<path d="M{X(t):.0f} {y-4} V{y+42}" stroke="{f}" stroke-width="4"/>'+tx(X(t),y-11,s,16,700,f,a)
G,R,K,V='#0b6b3a','#c2410c','#d9d9e0','#1f5fbf'
o=tx(16,28,'You cut in halfway. What happens?',22,700)
y=64; o+=tx(16,y,'Nobody cuts in',18,700)+bar(0,u,y+34,K,'works')+flag(u,y+34,f'finished',G)
y=170; o+=tx(16,y,'1. You stop it',18,700)
o+=bar(0,c,y+48,'#f0f0f3','lost','#77777f','#a9a9b3','stroke-dasharray="6 5"')+bar(c,c+w1,y+48,'#cfe0f8',f'{w1:.0f} s',V)+bar(c+w1,u+l1,y+48,K,'starts again')
o+=flag(c,y+48,'you cut in',V)+flag(u+l1,y+48,'finished',G)
o+=tx(X(c),y+112,f'You wait {w1:.0f} seconds for an answer.',17,600,V)+tx(X(c),y+136,f'The work is finished {l1:.0f} seconds later.',17,600,R)
y=340; o+=tx(16,y,'2. You let it finish its thought',18,700)
o+=bar(0,u,y+48,K)+tx((X(0)+X(c))/2,y+73,'works',16,600,a='middle')+tx((X(c)+X(u))/2,y+73,'works on',16,600,a='middle')+bar(c,c+w2,y+92,'#cfe0f8',f'{w2:.0f} s',V,hh=34)
o+=flag(c,y+48,'you cut in',V)+flag(u,y+48,'finished',G)
o+=tx(X(c),y+152,f'You wait {w2:.0f} seconds for an answer.',17,600,V)+tx(X(c),y+176,'The work is finished on time.',17,600,G)
o+=tx(16,552,f'Is an answer now worth {l1:.0f} seconds of work?',18,700)
o+=tx(16,580,'Example: Opus, thinking level medium, a task of %d seconds.'%round(u),15,400,'#55555f')
open(sys.argv[2],'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 596" role="img" aria-label="Three lines of time. Nobody cuts in: finished after {u:.0f} seconds. Stop it: answer after {w1:.0f} seconds, work finished {l1:.0f} seconds later. Let it finish: answer after {w2:.0f} seconds, work on time."><rect width="560" height="596" fill="#fff"/>{o}</svg>')
print(u,w1,l1,w2,s['later'])
for m in('opus','sonnet','haiku'):
    for k in('hard','soft'):
        print(m,k,[(round(B[f'{m} {l} {k}']['wait'][0],1),round(B[f'{m} {l} {k}']['later'][0],1)) for l in('low','medium','high','xhigh','max')])
