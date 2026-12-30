# All experiments at a glance: what each asked, what ran, where we cut in, what came out.    python3 experiments.py OUT
# One small square = five runs. The counts stand in results/ (main, ways, small, main-round, baseline, confirm).
import sys
G,S,K='#0b6b3a','#55555f','#d9d9e0'
def tx(x,y,t,z=16,w=400,f='#16161a',a='start'): return f'<text x="{x:.1f}" y="{y:.1f}" style="font:{w} {z}px system-ui,sans-serif;fill:{f};text-anchor:{a}">{t}</text>'
o=tx(16,30,'What did we try? All experiments at a glance',20,700)+tx(16,55,'Grey bar: the agent works on a task. Black line: we cut in.',14.5)+'<rect x="16" y="67" width="8" height="8" fill="#8a8a96"/>'+tx(32,76,'= five runs. One run is one new session with one task.',14.5); y=92
P=(('First tests',450,'Does it do what you say?',(.35,),'4 seconds of thinking, then we cut in',('Two sentences: “how far are you?” and “leave that”.','3 models × 5 thinking levels × 3 ways that stop it,','each five times.'),('Opus and Sonnet: right in 298 of 300 runs.','Haiku: right in 129 of 150.')),
('Not thinking',120,'What if it does nothing, writes, or runs a command?',None,'',('Only Opus at medium. All six ways, each five times.',),('Nothing to do: every way is quick.','Otherwise stop it, or you may wait for the end.')),
('Nobody cuts in',180,'How long does a task take alone?',(),'no cut',('75 runs with the first tests, 105 for the big one.',),('The usual time. All the others are compared with it.',)),
('Big experiment',360,'How long do I wait, and is the work lost?',(.125,.25,.5,.75),'one cut, at 1/8, 1/4, half or 3/4',('3 tasks, 3 models, 5 levels, all six ways, with our','note or without it: 360 of 4,320 combinations, once each.'),('Stop it: a quick reply, but the work starts again.','Let it finish: everything is mostly done sooner.')),
('The test of the formula',40,'Can we say the wait before we run it?',(.125,.25,.5,.75),'20 new combinations, twice each',(),('Yes for Opus, and for Sonnet when it is stopped.','No for Haiku.')))
for name,n,ask,cuts,cap,ran,out in P:
    rows=-(-(n//5)//30); h=70+(38 if cuts is not None else 58)+len(ran)*20+len(out)*21+24+rows*10
    b=tx(16,y+26,name,19,700)+tx(544,y+26,f'{n} runs',19,700,a='end')+tx(16,y+49,ask,15.5,600); q=y+62
    for i in range(n//5): b+=f'<rect x="{16+i%30*10}" y="{q+i//30*10}" width="8" height="8" fill="#8a8a96"/>'
    q+=rows*10+8
    if cuts is None:
        for i,(t,f) in enumerate((('nothing','#fff'),('thinks',K),('writes',K),('command',K))): b+=f'<rect x="{16+i*133}" y="{q+6}" width="120" height="24" rx="3" fill="{f}" stroke="#a9a9b3"/>'+tx(16+i*133+(66 if 1 else 0),q+23,t,14,600,a='middle')+f'<path d="M{16+i*133+22} {q} v36" stroke="#16161a" stroke-width="4"/>'
        q+=58
    else:
        b+=f'<rect x="16" y="{q+4}" width="240" height="22" rx="3" fill="{K}"/>'+''.join(f'<path d="M{16+240*c:.1f} {q} v30" stroke="#16161a" stroke-width="4"/>' for c in cuts)+tx(268,q+20,cap,14.5); q+=50
    for t in ran: b+=tx(16,q,t,14.5); q+=20
    q+=4
    for t in out: b+=tx(16,q,'→ '+t if t==out[0] else t,14.5,700,G) if 0 else tx(16,q,t,15,700,G); q+=21
    o+=f'<rect x="6" y="{y}" width="548" height="{q-y-4}" rx="8" fill="#f7f7f9"/>'+b; y=q+6
o+=tx(16,y+12,'Before all this came a small trial of 96 runs. Black text: what we ran.',13.5,400,'#45454d')+tx(16,y+32,'Green: what came out.',13.5,400,'#45454d'); H=y+48
open(sys.argv[1],'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 {H}" role="img" aria-label="Five groups of runs: what each asked, how many runs, where we cut in, and what came out"><rect width="560" height="{H}" fill="#fff"/>{o}</svg>'); print(H)
