# Does the way I cut in change the result? One line for each of the six ways, cut in at half, in the style of goals_picture.py.
# python3 ways_picture.py goals.json OUT main-round.jsonl undisturbed.jsonl     (needs numpy)      Bars: Opus at medium, middle values, calculated.
# Dots: every finished run of Opus. If it could finish, a run cut in earlier or later is moved to a cut at half.
import json,os,sys
sys.path.insert(0,os.environ.get('KIT',os.path.dirname(os.path.abspath(__file__)))); from dots_shared import BLUE,BROWN,cloud,real
RUNS=real(sys.argv[3],sys.argv[4]); D=json.load(open(sys.argv[1]))
R={(r['choice'],r['goal']):r['middle'] for r in D['ways'] if (r['model'],r['level'],r['moment'])==('opus','medium',.5)}
U=[r['middle'] for r in D['rows'] if (r['model'],r['level'],r['moment'],r['choice'])==('opus','medium',.5,'do not cut in')][0]*2
G,K,V,BL,O,S='#0b6b3a','#d9d9e0','#1f5fbf','#cfe0f8','#f2b08c','#55555f'; CUT=184; X=lambda t:CUT+t*16.8
def tx(x,y,t,z=16,w=400,f='#16161a',a='start'): return f'<text x="{x:.1f}" y="{y:.1f}" style="font:{w} {z}px system-ui,sans-serif;fill:{f};text-anchor:{a}">{t}</text>'
def bar(a,b,y,hh,f,t=''): return f'<rect x="{X(a):.1f}" y="{y}" width="{X(b)-X(a):.1f}" height="{hh}" rx="3" fill="{f}"/>'+(tx((X(a)+X(b))/2,y+hh/2+5,t,14,600,a='middle') if t and X(b)-X(a)>7.6*len(t)+4 else '')
line=lambda t,y,f,h=30,w=4: f'<path d="M{X(t):.1f} {y-3} v{h}" stroke="{f}" stroke-width="{w}"/>'
o=tx(16,30,'Does the way I cut in change the result?',22,700)+f'<path d="M20 46 v20" stroke="{V}" stroke-width="4"/>'+tx(30,61,'first word of a reply',15)+f'<path d="M196 46 v20" stroke="#16161a" stroke-width="4"/>'+tx(206,61,'old work complete',15)+f'<rect x="352" y="47" width="22" height="18" rx="3" fill="{O}"/>'+tx(382,61,'until all is done',15)
o+=f'<circle cx="25" cy="84" r="5" fill="{BLUE}"/>'+tx(37,89,'a real run: first word of its reply',14.5)+f'<circle cx="305" cy="84" r="5" fill="{BROWN}"/>'+tx(317,89,'the same run: old work complete',14.5); y=104
for stop,head,say,ways in((1,'Three ways that stop it','Among them little: the reply comes at most a second later.',(('plugin','Plugin: hard','nobody types'),('key','Steering: send now','Enter, Ctrl+X, Ctrl+S'),('escape','Escape, then send','Escape first'))),(0,'Three ways that let it finish','Here is the big difference: later reply, sooner all done.',(('enter','Steering','only Enter'),('plugin-gentle','Plugin: gentle','nobody types'),('monitor','Monitor','the agent listens itself')))):
    step=80 if stop else 100; box=72+3*step
    o+=f'<rect x="6" y="{y}" width="548" height="{box}" rx="8" fill="#f7f7f9"/>'+tx(16,y+28,head,20,700)+tx(16,y+51,say,15.5,700,G); q=y+66
    for w,name,how in ways:
        a,b=R[w,'A'],R[w,'B']; b=b if stop else max(b,U/2); e=max(a,b); g=[r for r in RUNS if r['way']==w]
        put=(lambda r,v: r[v]/r['usual']*U) if stop else (lambda r,v: (r['moment']+r[v]/r['usual']-.5)*U)
        o+=tx(16,q+17,name,15,700)+tx(16,q+36,how,13,400,S)
        o+=(bar(0,a,q,24,BL)+bar(a,b,q,24,K,'starts again')) if stop else (bar(0,b,q,24,K,'works on')+bar(b,a,q,24,BL))
        o+=line(a,q,V)+line(b,q,'#16161a')+bar(0,e,q+29,20,O,f'you wait {e:.0f} s')+line(0,q,'#16161a',step-10,3)
        blue=[r['first'] if stop else put(r,'first') for r in g]; o+=cloud([X(v) for v in blue],q+57,BLUE)+cloud([X(put(r,'number_after')) for r in g],q+57 if stop else q+78,BROWN)
        print(w,len(g),round(a,1),round(b,1),'reply',[round(v,1) for v in sorted(blue)]); q+=step
    y+=box+10
for i,t in enumerate(('Example: Opus at medium, cut in at half. Bars: middle values, calculated.',f'Dots: all {len(RUNS)} finished runs of Opus, every level, converted to this task','and to a cut at half (after a stop, the blue ones stay as they are).')): o+=tx(16,y+12+i*20,t,13.5,400,'#45454d')
H=y+66
open(sys.argv[2],'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 {H}" role="img" aria-label="Six ways to cut in. The three that stop the agent bring a reply after about 3 to 4 seconds and all is done after 15. The three that let it finish bring the reply after 7 to 9 seconds, and then all is done"><rect width="560" height="{H}" fill="#fff"/>{o}</svg>'); print(H)
