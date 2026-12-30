# The first picture of question 5: the same interruption, three wishes. Above what the agent does, below you: waiting until you have what you wanted.
# python3 goals_picture.py bars.json OUT      Opus at medium, cut in at half, middle values, calculated.
# Dots: every run of Opus that was cut in at half, all five levels. A reply after a stop in its own seconds; the rest converted to the length of this task.
# python3 goals_picture.py bars.json OUT main-round.jsonl undisturbed.jsonl     (needs numpy)
import json,os,sys
sys.path.insert(0,os.environ.get('KIT',os.path.dirname(os.path.abspath(__file__)))); from dots_shared import BLUE,BROWN,cloud,pick,real,seconds
RUNS=real(sys.argv[3],sys.argv[4])
RUNS=[x for x in RUNS if x['share']==.5]; NEAR=[0,0]
B=json.load(open(sys.argv[1])); h,s=B['opus medium hard'],B['opus medium soft']; c=h['usual']/2
w1,d1,w2,d2=h['wait'][0],c+h['later'][0],s['wait'][0],c+max(s['later'][0],0)
G,R,K,V,BL,O,S='#0b6b3a','#c2410c','#d9d9e0','#1f5fbf','#cfe0f8','#f2b08c','#55555f'; CUT,END=196,20.2; X=lambda t:CUT+t*(344/END)
def tx(x,y,t,z=16,w=400,f='#16161a',a='start'): return f'<text x="{x:.1f}" y="{y:.1f}" style="font:{w} {z}px system-ui,sans-serif;fill:{f};text-anchor:{a}">{t}</text>'
def bar(a,b,y,hh,f,t='',tc='#16161a',more=''): return f'<rect x="{X(a):.1f}" y="{y}" width="{X(b)-X(a):.1f}" height="{hh}" rx="3" fill="{f}" {more}/>'+(tx((X(a)+X(b))/2,y+hh/2+5,t,14,600,tc,'middle') if t and X(b)-X(a)>8*len(t) else '')
def way(y,name,stop,want,best):
    end=max({'reply':[w1,w2],'work':[d1,d2],'both':[max(w1,d1),max(w2,d2)]}[want][0 if stop else 1],.1); o=tx(16,y+13,name+(' ✓' if best else ''),17,700,G if best else '#16161a'); y+=22
    o+=tx(16,y+17,'agent',14,400,S)+tx(16,y+48,'you',14,700)
    if stop: o+=bar(-c,0,y,24,'#f0f0f3','lost','#77777f','stroke="#a9a9b3" stroke-width="1.5" stroke-dasharray="6 5"')+bar(0,w1,y,24,BL)+bar(w1,d1,y,24,K,'starts again')
    else: o+=bar(-c,0,y,24,K,'works')+bar(0,d2,y,24,K,'works on')+bar(d2,w2,y,24,BL)
    for t,f,n in((w1 if stop else w2,V,'reply'),(d1 if stop else d2,'#16161a','work')): o+=f'<path d="M{X(t):.1f} {y-2} v28" stroke="{f}" stroke-width="4"/>'
    t=f'you wait {end:.0f} s'; o+=bar(0,end,y+32,22,O,t)+(tx(X(end)+8,y+48,f'✓ {end:.0f} s: you have it',15,700,G) if X(end)-X(0)<=8*len(t) else tx(X(end)+8,y+48,'✓ you have it' if X(end)<430 else '✓',15,700,G))
    g=pick(RUNS,stop); blue,brown=seconds(g,stop,2*c); mine={'reply':blue,'work':brown,'both':sorted(max(a['first'] if stop else a['first']/a['usual']*2*c,a['number_after']/a['usual']*2*c) for a in g)}[want]
    NEAR[0]+=sum(abs(v-end)<=3 for v in mine); NEAR[1]+=len(g)
    return o+cloud([X(v) for v in blue],y+61,BLUE,want!='work')+cloud([X(v) for v in brown],y+61 if stop else y+82,BROWN,want!='reply')
o=tx(16,30,'It depends on what you want',22,700)+tx(16,56,'The agent does the same. Your wait ends when you have what you want.',14)
o+=f'<path d="M22 72 v20" stroke="{V}" stroke-width="4"/>'+tx(32,87,'first word of a reply')+f'<path d="M212 72 v20" stroke="#16161a" stroke-width="4"/>'+tx(222,87,'old work complete')+f'<rect x="380" y="73" width="24" height="18" rx="3" fill="{O}"/>'+tx(412,87,'you wait')+f'<circle cx="25" cy="108" r="5" fill="{BLUE}"/>'+tx(37,108+5,'a real run: first word of its reply',14.5)+f'<circle cx="305" cy="108" r="5" fill="{BROWN}"/>'+tx(317,108+5,'the same run: old work complete',14.5)
y=128
for want,t,best,line in(('reply','Wish 1: only a reply','stop','Stop it: you only wait for the reply, not for the work.'),('work','Wish 2: only the old work','finish','Let it finish: then it is done as soon as without you.'),('both','Wish 3: both','finish','Let it finish: then both come soon after each other.')):
    o+=f'<rect x="6" y="{y}" width="548" height="312" rx="8" fill="#f7f7f9"/>'+tx(16,y+26,t,19,700)+tx(544,y+26,{'reply':'“Just tell me something.”','work':'“Just finish it.”','both':'“Tell me something, and finish it.”'}[want],15,400,S,'end'); a=y+40
    o+=way(a,'Stop it',1,want,best=='stop')+way(a+108,'Let it finish',0,want,best=='finish')+''.join(f'<path d="M{CUT} {q+16} v{82 if q==a else 102}" stroke="#16161a" stroke-width="3"/>'+tx(CUT,q+11,'you cut in',13,700,a='middle') for q in(a,a+108))
    o+=tx(16,y+298,'→ '+line,14,700,G); y+=322
o+=tx(16,y+12,'Example: Opus at medium, cut in at half of the task. Bars: middle values.',13.5,400,'#45454d')+tx(16,y+32,'Dots: every finished run of Opus that was cut in at half, at every thinking level,',13.5,400,'#45454d')+tx(16,y+52,'converted to this task (not the reply after a stop). Pale: not your wish.',13.5,400,'#45454d'); H=y+68
open(sys.argv[2],'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 {H}" role="img" aria-label="The same interruption for three wishes: only a reply, stop it; only the old work or both, let it finish. Below the agent a line shows how long you wait"><rect width="560" height="{H}" fill="#fff"/>{o}</svg>'); print(H,round(w1,1),round(d1,1),round(w2,1),round(d2,1),round(c,1))
