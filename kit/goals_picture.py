# What do you want? The pipeline on top, one block for each wish below. Example Opus medium, numbers from results/bars.json.
import json,sys
B=json.load(open(sys.argv[1])); h,s=B['opus medium hard'],B['opus medium soft']; c=h['usual']/2
w1,e1=h['wait'][0],c+h['later'][0]; w2,e2=s['wait'][0],c+s['later'][0]
G,R,V,P,K='#0b6b3a','#c2410c','#1f5fbf','#6b4a9e','#c9c9d2'
def tx(x,y,t,z=16,w=400,f='#16161a',a='start'): return f'<text x="{x:.0f}" y="{y}" style="font:{w} {z}px system-ui,sans-serif;fill:{f};text-anchor:{a}">{t}</text>'
o=tx(14,28,'It depends on what you want',22,700)
st=[('1','Your words','arrive',P),('2','First word','of a reply',V),('3','The old work','is complete',G)]
for i,(n,a,b,f) in enumerate(st):
    x=92+i*188
    if i: o+=f'<path d="M{x-188+22} 66 H{x-26}" stroke="#77777f" stroke-width="3"/><path d="M{x-30} 58 L{x-18} 66 L{x-30} 74 Z" fill="#77777f"/>'
    o+=f'<circle cx="{x}" cy="66" r="18" fill="{f}"/>'+tx(x,72,n,18,700,'#fff','middle')+tx(x,104,a,15,600,a='middle')+tx(x,123,b,15,600,a='middle')
goals=[('“Tell me something.”','Only the reply counts','2',w1,w2,V,''),
 ('“Leave that, do something new.”','Only the reply counts, the old work may go','2',w1,w2,V,''),
 ('“Finish first, I can wait.”','Only the old work counts','3',e1,e2,G,''),
 ('“Tell me something, and finish it.”','Both count: everything done','2 3',max(w1,e1),max(w2,e2),G,'')]
X0,W=150,300; X=lambda t:X0+t/16*W
y=150
for t,why,n,a,b,f,_ in goals:
    best=0 if a<b else 1
    o+=f'<rect x="8" y="{y}" width="544" height="116" rx="8" fill="#f6f6f8"/>'+tx(18,y+25,t,18,700)
    for k,d in enumerate(n.split()): o+=f'<circle cx="{26+k*24}" cy="{y+43}" r="10" fill="{V if d=="2" else G}"/>'+tx(26+k*24,y+48,d,13,700,'#fff','middle')
    o+=tx(18+len(n.split())*24,y+48,why,15,400,'#45454d')
    for k,(nm,v) in enumerate((('stop it',a),('let it finish',b))):
        yy=y+59+k*26; win=k==best
        o+=tx(X0-8,yy+16,nm,15,700 if win else 400,G if win else '#16161a','end')+f'<rect x="{X0}" y="{yy}" width="{X(v)-X0:.0f}" height="21" rx="3" fill="{G if win else K}"/>'+tx(X(v)+8,yy+16,f'{v:.0f} s'+('  ✓' if win else ''),15,700 if win else 400,G if win else '#45454d')
    y+=126
o+=f'<rect x="8" y="{y}" width="544" height="58" rx="8" fill="#fff" stroke="#a9a9b3" stroke-width="2" stroke-dasharray="6 5"/>'+tx(18,y+25,'“Do it differently: take 4 instead of 5.”',18,700)+tx(18,y+46,'We did not test this.',15,400,'#45454d')
y+=84; o+=tx(14,y,'✓ = quicker. Example: Opus at medium, cut in at half of the task.',15,400,'#55555f')+tx(14,y+22,'Seconds from the cut on, calculated.',15,400,'#55555f')+tx(14,y+44,'If you let it finish, 3 comes before 2.',15,400,'#55555f'); H=y+60
open(sys.argv[2],'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 {H}" role="img" aria-label="Four wishes. Only a reply, or leave the old work: stopping is quicker. Only the old work, or both: letting it finish is quicker. Changing the work was not tested."><rect width="560" height="{H}" fill="#fff"/>{o}</svg>'); print(H,w1,w2,e1,e2)
