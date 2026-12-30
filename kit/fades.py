# How much time does each way cost? All six ways at three stations: words arrive, first word of the reply, old work complete.
# python3 fades.py OUT main-round.jsonl undisturbed.jsonl     (needs numpy)      Every dot is one real run of Opus, all levels, all moments of the cut. Measured.
# Clock of stations 1 and 2: from the cut if the way stops the agent, from the end of the old thought if it waits for it. Station 3: from the cut; converted to one task and a cut at half.
# Share: of the differences between runs of the same thinking level (logarithm of the seconds), the part that the way explains; "chance": 95 % of 1,000 shufflings stay below it.
import math,os,random,statistics,sys
sys.path.insert(0,os.environ.get('KIT',os.path.dirname(os.path.abspath(__file__)))); from dots_shared import BLUE,BROWN,cloud,real,HARD
RUNS=real(sys.argv[2],sys.argv[3]); U=13.36; random.seed(1); stops=lambda r:r['way'] in HARD
PURPLE,G,S,O='#6b4a9e','#0b6b3a','#55555f','#a34a1c'
GROUPS=((1,(('plugin','Plugin: hard'),('key','Steering: send now'),('escape','Escape, then send'))),(0,(('enter','Steering'),('plugin-gentle','Plugin: gentle'),('monitor','Monitor'))))
def value(r,n):
    if n==3: return (r['number_after']/r['usual']+(0 if stops(r) else r['moment']-.5))*U
    return r[('arrived_after','first')[n-1]]-(0 if stops(r) else r['number_after'])
def tx(x,y,t,z=16,w=400,f='#16161a',a='start'): return f'<text x="{x:.1f}" y="{y:.1f}" style="font:{w} {z}px system-ui,sans-serif;fill:{f};text-anchor:{a}">{t}</text>'
mean=lambda a:sum(a)/len(a)
def part(names,vals):
    d={}
    for n,v in zip(names,vals): d.setdefault(n,[]).append(v)
    return sum(len(a)*mean(a)**2 for a in d.values())/sum(v*v for v in vals)
def share(runs,n):
    lev={}; logs=[math.log(max(.05,value(r,n))) for r in runs]
    for r,v in zip(runs,logs): lev.setdefault(r['level'],[]).append(v)
    vals=[v-mean(lev[r['level']]) for r,v in zip(runs,logs)]; names=[r['way'] for r in runs]; own=part(names,vals); ch=[]
    for _ in range(1000): random.shuffle(names); ch.append(part(names,vals))
    return own,sorted(ch)[949]
o=tx(16,30,'How much time does each way cost?',22,700)+tx(16,55,'Dots: real runs. Diamond: the middle one, with its seconds.',14.5)
o+=tx(16,77,'Clock in 1 and 2: from your cut, if the way stops the agent.',14.5)+tx(16,97,'From the end of its old thought, if the way waits for it.',14.5); y=112
for n,head,colour,lo,hi,ticks,say in((1,'Your words reach the model',PURPLE,0,1.6,(0,.4,.8,1.2,1.6),'Each way costs its own fixed time. That can be predicted.'),(2,'First word of the reply',BLUE,0,7.5,(0,2,4,6),'Now the model’s own time covers most of it.'),(3,'Old work complete',BROWN,0,22,(0,5,10,15,20),'Only stop or wait still counts, not which of the three.')):
    X=lambda v:190+(min(max(v,lo),hi)-lo)/(hi-lo)*300; box=350+(22 if n==2 else 0)
    o+=f'<rect x="6" y="{y}" width="548" height="{box}" rx="8" fill="#f7f7f9"/><circle cx="28" cy="{y+23}" r="12" fill="{colour}"/>'+tx(28,y+29,str(n),16,700,'#fff','middle')+tx(48,y+29,head,19,700)+tx(16,y+53,say,14.5,700,G)
    for t in ticks: o+=f'<path d="M{X(t):.1f} {y+80} v{box-92}" stroke="#16161a" stroke-opacity=".13"/>'+tx(X(t),y+76,f'{t:g} s',13,400,S,'middle')
    q=y+88
    for stop,ways in GROUPS:
        own=[r for r in RUNS if stops(r)==bool(stop)]; s,c=share(own,n)
        o+=tx(16,q+13,'Seconds after your cut:' if stop or n==3 else 'Seconds after the end of its thought:',14.5,700); q+=23
        if n==2 and not stop: o+=tx(16,q+11,f'Before that you wait for the thought: about {statistics.median(value(r,3) for r in own):.0f} seconds, if you cut in at half.',13.5,400,S); q+=22
        for w,name in ways:
            v=sorted(value(r,n) for r in own if r['way']==w); m=statistics.median(v)
            o+=tx(178,q+12,name,14,600,a='end')+cloud([X(k) for k in v],q,colour,step=7)+f'<path d="M{X(m):.1f} {q-2} l8 8 l-8 8 l-8 -8z" fill="#fff" stroke="#16161a" stroke-width="2.5"/>'+tx(544,q+12,f'{m:.1f} s' if n>1 else f'{m:.2f} s',14,700,colour,'end')
            print(n,w,len(v),round(m,2),[round(k,2) for k in (v[0],v[-1])]); q+=28
        o+=tx(16,q+11,f'The way explains {100*s:.0f} % of the differences here'+(': just chance' if s<=c else ': little more than chance' if s<1.5*c else ''),13,400,S); print(n,'stop' if stop else 'wait',round(s,3),round(c,3)); q+=24
    y+=box+10
ALL=[q for m in ('opus','sonnet','haiku') for q in real(sys.argv[2],sys.argv[3],m)]
X=lambda v:190+v/1.6*300; o+=f'<rect x="6" y="{y}" width="548" height="272" rx="8" fill="#f7f7f9"/>'+tx(16,y+28,'Does 1 depend on the task or the question? No.',19,700)+tx(16,y+52,'Each thin line is the middle of one group: one task, one model, one level, one',13.5)+tx(16,y+69,'question, with or without the note, one moment. They lie on top of each other.',13.5); q=y+80
for stop,ways in GROUPS:
    o+=tx(16,q+13,'Seconds after your cut:' if stop else 'Seconds after the end of its thought:',14.5,700); q+=22
    for w,name in ways:
        g=[r for r in ALL if r['way']==w]; ms=[]
        for k in('task','model','level','question','text','share'):
            for u in sorted({str(a[k]) for a in g}): ms.append(statistics.median(value(a,1) for a in g if str(a[k])==u))
        o+=tx(178,q+13,name,14,600,a='end')+''.join(f'<path d="M{X(m):.1f} {q} v17" stroke="{PURPLE}" stroke-width="2" stroke-opacity=".6"/>' for m in ms)+tx(X(max(ms))+10,q+13,f'{min(ms):.2f} to {max(ms):.2f} s',14,700,PURPLE); print(w,len(g),len(ms),round(min(ms),3),round(max(ms),3)); q+=23
y+=282
for i,t in enumerate((f'1 to 3: all {len(RUNS)} finished runs of Opus, every thinking level. Measured.',f'Last part: {len(ALL)} finished runs of all three models. Part 3 is converted to','one task of 13 seconds, cut in at half. The scales of the parts differ.','Looked at after we had the data.')): o+=tx(16,y+12+i*20,t,13.5,400,'#45454d')
H=y+86
open(sys.argv[1],'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 {H}" role="img" aria-label="Six ways at three stations. Until the words arrive each way has its own fixed time: 0.2, 0.9 and 1.3 seconds if it stops the agent, 0.15 after the old thought if it waits. At the reply the ways overlap. When the old work is complete, only stopping or waiting counts"><rect width="560" height="{H}" fill="#fff"/>{o}</svg>'); print(H)
