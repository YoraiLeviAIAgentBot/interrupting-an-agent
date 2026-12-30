# Early or late? One task, cut in at four moments: above what the agent does, below it your wait until everything is done.
# python3 early_late.py goals.json OUT main-round.jsonl undisturbed.jsonl      Bars: Opus at medium, middle values, calculated.
# Dots: every run of Opus, all five levels, measured; its wait in task lengths, times the task length of the example.     (needs numpy)
import json,os,statistics,sys
sys.path.insert(0,os.environ.get('KIT',os.path.dirname(os.path.abspath(__file__)))); from dots_shared import BLUE,BROWN,cloud,pick,real,seconds
RUNS=real(sys.argv[3],sys.argv[4])
R={(r['moment'],r['choice'],r['goal']):r['middle'] for r in json.load(open(sys.argv[1]))['rows'] if (r['model'],r['level'])==('opus','medium')}
M=((.125,'1/8'),(.25,'1/4'),(.5,'half'),(.75,'3/4')); U=R[.5,'do not cut in','B']/.5
G,K,V,BL,O,S='#0b6b3a','#d9d9e0','#1f5fbf','#cfe0f8','#f2b08c','#55555f'; X=lambda t:78+t*16.6
def tx(x,y,t,z=16,w=400,f='#16161a',a='start'): return f'<text x="{x:.1f}" y="{y:.1f}" style="font:{w} {z}px system-ui,sans-serif;fill:{f};text-anchor:{a}">{t}</text>'
def bar(a,b,y,hh,f,t='',tc='#16161a',more=''): return f'<rect x="{X(a):.1f}" y="{y}" width="{X(b)-X(a):.1f}" height="{hh}" rx="3" fill="{f}" {more}/>'+(tx((X(a)+X(b))/2,y+hh/2+5,t,14,600,tc,'middle') if t and X(b)-X(a)>7.6*len(t)+4 else '')
line=lambda t,y,f,h=30,w=4: f'<path d="M{X(t):.1f} {y-3} v{h}" stroke="{f}" stroke-width="{w}"/>'
o=tx(16,30,'Does it matter when I cut in?',22,700)+f'<path d="M20 46 v20" stroke="#16161a" stroke-width="3"/>'+tx(28,61,'you cut in',15)+f'<path d="M122 46 v20" stroke="{V}" stroke-width="4"/>'+tx(132,61,'first word of a reply',15)+f'<rect x="298" y="47" width="22" height="18" rx="3" fill="{O}"/>'+tx(328,61,'you wait until all is done',15); y=108; near=total=same=soft=nearb=hardb=0
o+=''+f'<circle cx="25" cy="84" r="5" fill="{BLUE}"/>'+tx(37,84+5,'a real run: first word of its reply',14.5)+f'<circle cx="305" cy="84" r="5" fill="{BROWN}"/>'+tx(317,84+5,'the same run: old work complete',14.5)
for stop,head,say in((1,'Stop it','No: it starts again from the beginning, every time.'),(0,'Let it finish','Yes: the later you cut in, the shorter you wait.')):
    o+=f'<rect x="6" y="{y}" width="548" height="{390 if stop else 466}" rx="8" fill="#f7f7f9"/>'+tx(16,y+28,head,20,700)+tx(16,y+51,say,15.5,700,G); q=y+62
    for m,l in M:
        c=m*U; w,e=R[m,'stop' if stop else 'finish','A'],R[m,'stop' if stop else 'finish','C']; e=max(e,w)
        o+=tx(16,q+18,l,17,700)
        if stop: o+=bar(0,c,q,24,'#f0f0f3','lost','#77777f','stroke="#a9a9b3" stroke-width="1.5" stroke-dasharray="6 5"')+bar(c,c+w,q,24,BL)+bar(c+w,c+e,q,24,K,'starts again')
        else: o+=bar(0,U,q,24,K)+(tx((X(0)+X(c))/2,q+17,'works',14,600,a='middle') if X(c)-X(0)>46 else '')+(tx((X(c)+X(U))/2,q+17,'works on',14,600,a='middle') if X(U)-X(c)>70 else '')+bar(U,c+w,q,24,BL)
        o+=line(c+w,q,V)+bar(c,c+e,q+29,20,O,f'you wait {e:.0f} s')+(tx(X(c+e)+8,q+44,f'you wait {e:.0f} s',14,600) if X(c+e)-X(c)<96 else '')+line(c,q,'#16161a',72 if stop else 92,3)
        g=pick(RUNS,stop,share=m); blue,brown=seconds(g,stop,U); total+=len(g)
        both=[max(a['first'] if stop else a['first']/a['usual']*U,a['number_after']/a['usual']*U) for a in g]; near+=sum(abs(v-e)<=3 for v in both); nearb+=sum(abs(v-w)<=1 for v in blue)*stop; hardb+=len(blue)*stop
        o+=cloud([X(c+v) for v in blue],q+57,BLUE)+cloud([X(c+v) for v in brown],q+57 if stop else q+78,BROWN); q+=80 if stop else 100
    y+=400 if stop else 476
o+=tx(16,y+12,'Example: Opus at medium. On the left: how much of the task was done.',13.5,400,'#45454d')+tx(16,y+32,f'Bars: middle values, calculated. Dots: all {total} finished runs of Opus,',13.5,400,'#45454d')+tx(16,y+52,'every thinking level, converted to this task (after a stop only the brown ones).',13.5,400,'#45454d')+tx(16,y+78,f'Converted, {near} of {total} runs end within 3 seconds of their bar.',15,700)+tx(16,y+100,f'Stopped: {nearb} of {hardb} replies come within 1 second of the blue line.',14.5,700); H=y+116
open(sys.argv[2],'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 {H}" role="img" aria-label="One task cut in at one eighth, a quarter, half and three quarters. If you stop it, you wait about 15 seconds each time. If you let it finish, the wait gets shorter the later you cut in"><rect width="560" height="{H}" fill="#fff"/>{o}</svg>'); print(H,round(U,1),'stop reply within 1 s',nearb,hardb)
