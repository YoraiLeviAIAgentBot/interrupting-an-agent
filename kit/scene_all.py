# The second picture of the report: the scene of scene.svg for every model and thinking level.    python3 scene_all.py bars.json OUT main-round.jsonl undisturbed.jsonl
# Same bars, colours and stop lines. One scale per model, the cut at one place. Seconds: bars.json, calculated, cut in at half.
import json,sys
import os
sys.path.insert(0,os.environ.get('KIT',os.path.dirname(os.path.abspath(__file__)))); from dots_shared import BLUE,BROWN,cloud,pick,real,seconds
B=json.load(open(sys.argv[1])); X0,ROOM=96,420
G,R,K,V,BL,S='#0b6b3a','#c2410c','#d9d9e0','#1f5fbf','#cfe0f8','#55555f'
def tx(x,y,t,z=16,w=400,f='#16161a',a='start'): return f'<text x="{x:.1f}" y="{y:.1f}" style="font:{w} {z}px system-ui,sans-serif;fill:{f};text-anchor:{a}">{t}</text>'
def bar(a,b,y,f,t='',tc='#16161a',more=''): return f'<rect x="{a:.1f}" y="{y}" width="{max(b-a,0):.1f}" height="26" rx="3" fill="{f}" {more}/>'+(tx((a+b)/2,y+18,t,14,600,tc,'middle') if t and b-a>8*len(t)+6 else '')
def pin(x,y,t,f,at): w=14+8.2*len(t); return f'<path d="M{x:.1f} {y-3} v29" stroke="{f}" stroke-width="4"/><rect x="{at-w/2:.1f}" y="{y-23}" width="{w:.1f}" height="20" rx="10" fill="{f}"/>'+tx(at,y-8,t,14,700,'#fff','middle')
o=tx(16,30,'You cut in halfway. How long with your model?',20,700)
o+=f'<rect x="16" y="46" width="42" height="20" rx="10" fill="{V}"/>'+tx(37,61,'3 s',14,700,'#fff','middle')+tx(66,62,'first word of a reply')
o+=f'<rect x="236" y="46" width="46" height="20" rx="10" fill="{G}"/>'+tx(259,61,'8 s',14,700,'#fff','middle')+f'<rect x="288" y="46" width="46" height="20" rx="10" fill="{R}"/>'+tx(311,61,'15 s',14,700,'#fff','middle')+tx(342,62,'everything done')+tx(236,83,'green: quicker way, red: slower, grey: equal',12.5,400,S)
o+=f'<circle cx="24" cy="106" r="5" fill="{BLUE}"/>'+tx(36,111,'a real run: first word',14.5)+f'<circle cx="236" cy="106" r="5" fill="{BROWN}"/>'+tx(248,111,'the same run: old work complete',14.5); y=126; never=of=0; L=('low','medium','high','xhigh','max')
for m,name in(('opus','Opus 5.6'),('sonnet','Sonnet 5.6'),('haiku','Haiku 5.5')):
    o+=f'<path d="M16 {y} H544" stroke="#16161a" stroke-width="2"/>'+tx(16,y+27,name,20,700)+(tx(126,y+27,'only rough',15,600,R) if m=='haiku' else ''); y+=36
    runs=real(sys.argv[3],sys.argv[4],m)
    rows={(k,l):B[f'{m} {l} {k}'] for k in('hard','soft') for l in L}
    end={(k,l):max(b['wait'][0],b['usual']/2+b['later'][0]) for (k,l),b in rows.items()}
    left=max(b['usual']/2 for b in rows.values()); one=ROOM/(left+max(end.values())); cut=X0+left*one
    for k,title in(('hard','You stop it'),('soft','You let it finish its thought')):
        o+=tx(16,y+18,title,17,700); y+=30; top=y
        for l in L:
            b=rows[k,l]; h=b['usual']/2; w,e=b['wait'][0],end[k,l]; X=lambda t:cut+t*one; X1=X(-h); other=end['soft' if k=='hard' else 'hard',l]
            c=S if round(e)==round(other) else R if e>other else G; y+=24
            o+=tx(X1-10,y+18,l,15,400,S,'end')
            at=max(X(w),cut+22)
            if k=='hard':
                never+=(b['runs']-b['finished'])*(m=='haiku'); of+=b['runs']*(m=='haiku')
                o+=bar(X1,cut,y,'#f0f0f3','lost','#77777f','stroke="#a9a9b3" stroke-width="1.5" stroke-dasharray="6 5"')+bar(cut,X(w),y,BL)+bar(X(w),X(e),y,K,'starts again')
                o+=pin(X(e),y,f'{e:.0f} s',c,max(X(e),at+43))+pin(X(w),y,f'{w:.0f} s',V,at)
            else:
                done=min(h+max(b['later'][0],0),w); o+=bar(X1,cut,y,K,'works')+bar(cut,X(done),y,K,'works on')+bar(X(done),X(w),y,BL)
                o+=pin(X(w),y,f'{w:.0f} s',V,X(w)-4)+f'<rect x="{X(w)+20:.1f}" y="{y-23}" width="{14+8.6*len(f"{e:.0f} s"):.1f}" height="20" rx="10" fill="{c}"/>'+tx(X(w)+27+4.3*len(f'{e:.0f} s'),y-8,f'{e:.0f} s',14,700,'#fff','middle')
            g=[x for x in pick(runs,k=='hard',level=l,share=.5)]
            o+=cloud([X(x['first']) for x in g if x['first']<max(end.values())*1.05],y+33,BLUE,lanes=2)+cloud([X(x['number_after']) for x in g if x['number_after']<max(end.values())*1.05],y+33 if k=='hard' else y+42,BROWN,lanes=2); late=sum(x['number_after']>=max(end.values())*1.05 for x in g); o+=tx(544,y+38,f'{late} later →',13,700,BROWN,'end') if late else ''; y+=52 if k=='hard' else 54
        o+=f'<path d="M{cut} {top+2} V{y+2}" stroke="#16161a" stroke-width="3"/>'+tx(cut,y+17,'you cut in',14,700,a='middle'); y+=30
    y+=4
for i,t in enumerate(('Bars: seconds from your cut on, middle values, calculated from all runs.','Dots: only the one to four runs that were cut in at half, in their own seconds.','All bars of one model have the same scale: a longer bar means more seconds.',f'Stopped Haiku: {never} of {of} runs never got to a right result.')): o+=tx(16,y+10+i*20,t,13.5,400,'#45454d')
H=y+86
open(sys.argv[2],'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 {H}" role="img" aria-label="For each model and thinking level: when the first word of a reply comes and when everything is done, if you stop it and if you let it finish"><rect width="560" height="{H}" fill="#fff"/>{o}</svg>'); print(H,{k:round(v/(rows[k]['usual']/2),2) for k,v in end.items()} if 0 else '')
for m in('opus','sonnet','haiku'):
    print(m,[round(max(B[f'{m} {l} {k}']['wait'][0],B[f'{m} {l} {k}']['usual']/2+B[f'{m} {l} {k}']['later'][0])/(B[f'{m} {l} {k}']['usual']/2),1) for k in('hard','soft') for l in L])
