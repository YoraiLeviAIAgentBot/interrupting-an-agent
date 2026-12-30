# Early or late: reply and everything done against the moment of the cut. Measured, no formula: middle run and the middle half of the runs.
import json,sys,statistics as st
R=[json.loads(l) for l in open(sys.argv[1])]; H=('plugin','key','escape'); S=(.125,.25,.5,.75); L=('1/8','1/4','1/2','3/4')
C={'stop':'#c2410c','finish':'#1f5fbf'}
def tx(x,y,t,z=15,w=400,f='#16161a',a='start'): return f'<text x="{x:.0f}" y="{y:.0f}" style="font:{w} {z}px system-ui,sans-serif;fill:{f};text-anchor:{a}">{t}</text>'
o=tx(14,28,'Cut in early or late?',22,700)+tx(14,54,'1 = as long as one whole task, from the cut on. Dot: middle run.',15,400,'#45454d')
PX=(70,330);PW=200;PH=150;y=100;T=2.0;lost=0
for i,t in enumerate(('First word of a reply','Everything done')): o+=tx(PX[i]-6,84,t,16,700)
for m in('opus','sonnet','haiku'):
    o+=tx(14,y+6,m.capitalize(),18,700)
    for pi,val in enumerate((lambda r:r['first'],lambda r:max(r['first'],r['number_after']))):
        x0=PX[pi]; Y=lambda v:y+24+PH-min(v,T)/T*PH; X=lambda k:x0+12+k*(PW-24)/3
        for g in(0,1,2): o+=f'<path d="M{x0} {Y(g):.0f} H{x0+PW}" stroke="{"#55555f" if g==1 else "#d4d4dc"}" stroke-width="{1.5 if g==1 else 1}"/>'+tx(x0-8,Y(g)+5,str(g),14,400,'#55555f','end')
        for nm in C:
            P=[]
            for k,s in enumerate(S):
                v=[val(r)/r['usual'] for r in R if r.get('used') and r.get('model')==m and r.get('way') and r['state']=='counts' and r.get('right') and (r['way'] in H)==(nm=='stop') and abs((r.get('share') or 0)-s)<.01 and isinstance(r.get('first'),(int,float)) and isinstance(r.get('number_after'),(int,float))]
                q=st.quantiles(v,n=4); P.append((X(k),st.median(v),q[0],q[2],len(v)))
            dx=-4 if nm=='stop' else 4
            o+='<path d="M'+' L'.join(f'{p[0]+dx:.1f} {Y(p[1]):.1f}' for p in P)+f'" fill="none" stroke="{C[nm]}" stroke-width="3"/>'
            for p in P: o+=f'<path d="M{p[0]+dx:.1f} {Y(p[2]):.1f} V{Y(p[3]):.1f}" stroke="{C[nm]}" stroke-width="1.5" opacity=".6"/><circle cx="{p[0]+dx:.1f}" cy="{Y(p[1]):.1f}" r="5" fill="{C[nm]}"/>'
            print(m,pi,nm,[(round(p[1],2),p[4]) for p in P])
        for k,l in enumerate(L): o+=tx(X(k),y+24+PH+18,l,14,400,'#45454d','middle')
    y+=PH+62
o+=f'<circle cx="20" cy="{y+2}" r="6" fill="{C["stop"]}"/>'+tx(32,y+7,'stop it',16,700,C['stop'])+f'<circle cx="110" cy="{y+2}" r="6" fill="{C["finish"]}"/>'+tx(122,y+7,'let it finish',16,700,C['finish'])+tx(232,y+7,'below: how much was done at the cut',14,400,'#45454d')
o+=tx(14,y+32,'Thin lines: the middle half of the runs. All five thinking levels together.',14,400,'#45454d')+tx(14,y+52,'Left out: 23 runs without a spoken reply or a right result, 21 of them Haiku.',14,400,'#45454d'); HH=y+68
open(sys.argv[2],'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 {HH}" role="img" aria-label="Reply and everything done against how much of the task was done at the cut, for each model, stop and let finish"><rect width="560" height="{HH}" fill="#fff"/>{o}</svg>'); print(HH)
