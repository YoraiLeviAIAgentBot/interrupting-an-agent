# The breakdown: the same line of time for every model and thinking level. python3 scene_all.py results/bars.json OUT
# Everything done = the later of two moments: the first word of a reply, and the old work complete (what was left at the cut + the calculated delay, always as it is, also when its range holds zero).
import json,sys
B=json.load(open(sys.argv[1]))
G,R,K,V,BL,N='#0b6b3a','#c2410c','#c9c9d2','#1f5fbf','#cfe0f8','#55555f'
def tx(x,y,t,z=15,w=400,f='#16161a',a='start'): return f'<text x="{x:.0f}" y="{y}" style="font:{w} {z}px system-ui,sans-serif;fill:{f};text-anchor:{a}">{t}</text>'
def rc(x,y,w,h,f): return f'<rect x="{x:.1f}" y="{y}" width="{max(w,1):.1f}" height="{h}" rx="3" fill="{f}"/>'
X0,W=140,196; o=tx(14,28,'The same for every model and level',21,700)
o+=rc(14,44,26,16,BL)+tx(46,58,'until the first word of a reply')+rc(290,44,26,16,K)+tx(322,58,'it works')
o+=f'<path d="M27 68 V88" stroke="{G}" stroke-width="4"/>'+tx(46,84,'old work complete')+f'<path d="M303 68 V88" stroke="#16161a" stroke-width="1.5" stroke-dasharray="4 3"/>'+tx(322,84,'complete, if nobody cuts in')
y=106
for m,top,note in(('opus',56,''),('sonnet',56,''),('haiku',96,'only rough; the line is longer here')):
    X=lambda t:X0+t/top*W
    o+=f'<path d="M14 {y} H546" stroke="#16161a" stroke-width="2"/>'+tx(14,y+26,m.capitalize(),20,700)+(tx(84,y+26,note,15,600,R) if note else '')+tx(346,y+47,'first word',13,600,V)+tx(424,y+47,'everything done',13,700)+tx(X(0),y+47,'you cut in',14,600,V,'middle')
    for t in range(40 if top>60 else 20,top,20): o+=tx(X(t),y+47,f'{t} s',14,400,'#55555f','middle')
    y+=56
    for l in('low','medium','high','xhigh','max'):
        h,s=B[f'{m} {l} hard'],B[f'{m} {l} soft']; u=h['usual']/2
        end={'stop':u+h['later'][0],'finish':u+s['later'][0]}; every={'stop':max(h['wait'][0],end['stop']),'finish':max(s['wait'][0],end['finish'])}
        same=round(every['stop'])==round(every['finish'])
        o+=rc(8,y-3,544,56,'#f6f6f8')+tx(14,y+29,l+('*' if m=='sonnet' and l in('xhigh','max') else ''),16,700)
        for k,(r,name) in enumerate(((h,'stop'),(s,'finish'))):
            yy=y+k*26; w,e=r['wait'][0],end[name]
            o+=tx(X0-6,yy+17,name,14,400,'#55555f','end')
            if k==0: o+=rc(X(0),yy+3,X(w)-X(0),18,BL)+rc(X(w),yy+3,X(e)-X(w),18,K)
            else: o+=rc(X(0),yy+1,X(e)-X(0),10,K)+rc(X(0),yy+12,X(w)-X(0),10,BL)
            o+=f'<path d="M{X(e):.1f} {yy} V{yy+24}" stroke="{G}" stroke-width="4"/>'
            gone=h['runs']-h['finished'] if k==0 else 0
            o+=tx(346,yy+17,f'{w:.0f} s',15,700,V)+tx(424,yy+17,f'{every[name]:.0f} s',15,700,N if same else R if k==0 else G)+(tx(478,yy+17,f'✕ {gone}/{h["runs"]}',14,700,R) if gone else '')
        print(m,l,{k:round(v,1) for k,v in every.items()},'equal' if same else '')
        o+=f'<path d="M{X(u):.1f} {y-3} V{y+53}" stroke="#16161a" stroke-width="1.5" stroke-dasharray="4 3"/>'; y+=62
    y+=12
for i,t in enumerate(('You always cut in at half of the task. All numbers are calculated.','Everything done: you have the reply, and the old work is complete.','Red: later. Green: sooner. Grey: equal.','* The dashed line probably lies 3 to 10 seconds too early.','✕ 4/12: 4 of 12 runs brought no right result and are not in the seconds.')): o+=tx(14,y+8+i*20,t,14,400,'#45454d')
H=y+102
open(sys.argv[2],'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 {H}" role="img" aria-label="For each model and thinking level two lines of time from the moment you cut in: stop it, and let it finish. Blue is the wait for the first word of a reply, the green mark is when the old work is complete."><rect width="560" height="{H}" fill="#fff"/>{o}</svg>')
