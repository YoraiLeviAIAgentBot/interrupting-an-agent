# What if it is not thinking? Three moments, all six ways: how long you wait for the answer.    python3 not_thinking.py ways.jsonl OUT
# Opus at medium, "What is 7 times 8?", five runs for each way and moment. The bar ends at the middle run, every dot is one run. Measured.
import json,os,statistics,sys
sys.path.insert(0,os.environ.get('KIT',os.path.dirname(os.path.abspath(__file__)))); from dots_shared import BLUE
R=[json.loads(l) for l in open(sys.argv[1])]; O,S,G='#f2b08c','#55555f','#0b6b3a'; X=lambda t:190+t*14.6
def tx(x,y,t,z=16,w=400,f='#16161a',a='start'): return f'<text x="{x:.1f}" y="{y:.1f}" style="font:{w} {z}px system-ui,sans-serif;fill:{f};text-anchor:{a}">{t}</text>'
W=(('Stop it',(('plugin','Plugin: hard'),('key','Steering: send now'),('escape','Escape, then send'))),('Let it finish',(('enter','Steering'),('plugin-gentle','Plugin: gentle'),('monitor','Monitor'))))
o=tx(16,30,'What if it is not thinking?',22,700)+tx(16,56,'You ask: “What is 7 times 8?” How long until the answer?',14.5)
o+=f'<rect x="16" y="69" width="24" height="18" rx="3" fill="{O}"/>'+tx(48,83,'you wait (middle of five runs)',14.5)+f'<circle cx="305" cy="78" r="5" fill="{BLUE}"/>'+tx(317,83,'a real run: its answer',14.5); y=102
for state,name,say in(('idle','It has nothing to do','Take any way: the answer comes after 1 to 2 seconds.'),('write','It is writing a long text','Stop it, or you wait until the text is finished.'),('command','It runs a command of 20 seconds','Only Plugin: gentle and Monitor wait for the command.')):
    o+=f'<rect x="6" y="{y}" width="548" height="272" rx="8" fill="#f7f7f9"/>'+tx(16,y+26,name,19,700)+tx(16,y+48,say,14.5,700,G); q=y+56
    for head,ways in W:
        o+=tx(16,q+15,head,14.5,700); q+=22
        for w,n in ways:
            v=sorted(r['answer_after'] for r in R if (r['way'],r['state'])==(w,state)); m=statistics.median(v); assert len(v)==5
            o+=tx(180,q+15,n,14,400,a='end')+f'<rect x="{X(0):.1f}" y="{q}" width="{m*14.6:.1f}" height="20" rx="3" fill="{O}"/>'+''.join(f'<circle cx="{X(t):.1f}" cy="{q+10}" r="4" fill="{BLUE}" fill-opacity=".85" stroke="#fff" stroke-width=".8"/>' for t in v)+tx(X(v[-1])+10,q+15,f'{m:.0f} s',14.5,700); print(state,w,m,v); q+=27
    o+=f'<path d="M{X(0):.1f} {y+60} V{y+262}" stroke="#16161a" stroke-width="3"/>'; y+=282
for i,t in enumerate(('The black line is your cut. 90 runs of Opus at medium, five for each way and','moment. Measured. Plain Steering moved the command into the background.')): o+=tx(16,y+12+i*20,t,13.5,400,'#45454d')
H=y+48
open(sys.argv[2],'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 {H}" role="img" aria-label="Seconds until the answer for six ways to cut in, when the agent has nothing to do, when it writes, and when it runs a command"><rect width="560" height="{H}" fill="#fff"/>{o}</svg>'); print(H)
