# The first picture of the report: one interruption on one line of time, with its three moments.
# Answer and end: results/bars.json (calculated). Arrival after a stop: middle of all stopped runs in results/main-round.jsonl (measured).
import json,sys,statistics
B=json.load(open(sys.argv[1])); h,s=B['opus medium hard'],B['opus medium soft']; u=h['usual']; c=u/2
w1,l1,w2=h['wait'][0],h['later'][0],s['wait'][0]
rows=[json.loads(l) for l in open(sys.argv[3])]
a1=statistics.median(r['arrived_after'] for r in rows if r.get('used') and str(r.get('model')).startswith('opus') and r.get('way') in('plugin','key','escape') and r.get('arrived_after') is not None)
import os; sys.path.insert(0,os.environ.get('KIT',os.path.dirname(os.path.abspath(__file__)))); from dots_shared import BLUE,BROWN,cloud,pick,real,seconds
RUNS=pick(real(sys.argv[3],sys.argv[4]),1,share=.5),pick(real(sys.argv[3],sys.argv[4]),0,share=.5)
X0,W=16,528; X=lambda t:X0+t/27*W
def dots(stop,y): blue,brown=seconds(RUNS[0 if stop else 1],stop,u); return cloud([X(c+v) for v in blue],y,BLUE)+cloud([X(c+v) for v in brown],y if stop else y+19,BROWN)
def tx(x,y,t,z=17,w=400,f='#16161a',a='start'): return f'<text x="{x:.0f}" y="{y}" style="font:{w} {z}px system-ui,sans-serif;fill:{f};text-anchor:{a}">{t}</text>'
def bar(a,b,y,f,t='',tc='#16161a',st='none',d='',hh=38): return f'<rect x="{X(a):.0f}" y="{y}" width="{X(b)-X(a):.0f}" height="{hh}" rx="4" fill="{f}" stroke="{st}" stroke-width="2" {d}/>'+(tx((X(a)+X(b))/2,y+25,t,16,600,tc,'middle') if t else '')
def dot(t,y,n,f): return f'<path d="M{X(t):.0f} {y} V{y+38}" stroke="{f}" stroke-width="4"/><circle cx="{X(t):.0f}" cy="{y-13}" r="12" fill="{f}"/>'+tx(X(t),y-7,n,16,700,'#fff','middle')
def line(y,n,f,t,b): return f'<circle cx="28" cy="{y-6}" r="11" fill="{f}"/>'+tx(28,y-1,n,15,700,'#fff','middle')+tx(48,y,t,17)+tx(544,y,b,17,700,f,'end')
G,R,K,V,P='#0b6b3a','#c2410c','#d9d9e0','#1f5fbf','#6b4a9e'
def cut(y): return f'<path d="M{X(c):.0f} {y-30} V{y+38}" stroke="#16161a" stroke-width="3"/>'+tx(X(c)-8,y-14,'you cut in',16,700,a='end')
o=tx(16,28,'You cut in halfway. What happens?',22,700)
o+=tx(16,62,'Nobody cuts in',18,700)+bar(0,u,74,K,'works')+f'<path d="M{X(u):.0f} 74 V112" stroke="{G}" stroke-width="4"/>'+tx(X(u)+8,99,'done',16,700,G)
o+=tx(16,150,'You stop it',18,700); y=192
o+=bar(0,c,y,'#f0f0f3','lost','#77777f','#a9a9b3','stroke-dasharray="6 5"')+bar(c,c+w1,y,'#cfe0f8')+bar(c+w1,u+l1,y,K,'starts again')
o+=cut(y)+dot(c+a1,y,'1',P)+dot(c+w1,y,'2',V)+dot(u+l1,y,'3',R)
for i,(n,f,t,b) in enumerate((('1',P,'Your words arrive','after %.0f second'%a1),('2',V,'First word of a reply','after %.0f seconds'%w1),('3',R,'Everything is done','after %.0f seconds'%(c+l1)))): o+=line(y+96+i*28,n,f,t,b)
o+=dots(1,y+50)+tx(16,380,'You let it finish its thought',18,700); y=422
o+=bar(0,u,y,K)+tx((X(0)+X(c))/2,y+25,'works',16,600,a='middle')+tx((X(c)+X(u))/2,y+25,'works on',16,600,a='middle')+bar(u,c+w2,y,'#cfe0f8')
o+=cut(y)+dot(u,y,'1',P)+dot(c+w2,y,'2',V)+f'<circle cx="{X(c+w2)+26:.0f}" cy="{y-13}" r="12" fill="{G}"/>'+tx(X(c+w2)+26,y-7,'3',16,700,'#fff','middle')
for i,(n,f,t,b) in enumerate((('1',P,'Your words arrive','when its thought is done'),('2',V,'First word of a reply','after %.0f seconds'%w2),('3',G,'Everything is done','after %.0f seconds'%max(c,w2)))): o+=line(y+112+i*28,n,f,t,b)
o+=dots(0,y+50)
o+=f'<circle cx="22" cy="634" r="5" fill="{BLUE}"/>'+tx(34,639,'a real run: first word of its reply',14.5)+f'<circle cx="290" cy="634" r="5" fill="{BROWN}"/>'+tx(302,639,'the same run: old work complete',14.5)+tx(16,676,'Do you need a reply now, or everything soon?',18,700)+tx(16,702,'Opus, thinking level medium. Seconds from the cut on.',14.5,400,'#55555f')+tx(16,722,'Dots: Opus at every level, cut in at half, converted to this task (not 2 after a stop).',13,400,'#55555f')
open(sys.argv[2],'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 738" role="img" aria-label="Stop it: your words arrive after {a1:.0f} second, the first word of a reply comes after {w1:.0f}, everything is done after {c+l1:.0f}. Let it finish: your words arrive when its thought is done, the first word of a reply comes after {w2:.0f} seconds, and then everything is done."><rect width="560" height="738" fill="#fff"/>{o}</svg>'); print(a1,w1,c+l1,u-c,w2)
