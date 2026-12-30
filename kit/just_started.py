# "I have only just started": every stopped Opus run that was asked about its work at half or 3/4.    python3 just_started.py main-round.jsonl OUT
# Grey bar: how long it had been thinking when we cut in. The words come from the field `said`, sorted by hand rule: started / begun after "just". Measured, looked at after the data.
import json,re,sys
G,S,K,O='#0b6b3a','#55555f','#d9d9e0','#a34a1c'
R=[r for r in map(json.loads,open(sys.argv[1])) if r.get('used') and r['state']=='counts' and r['model']=='opus' and r.get('question')=='work' and r.get('way') in('plugin','key','escape') and r['share']>=.5]
def tx(x,y,t,z=16,w=400,f='#16161a',a='start'): return f'<text x="{x:.1f}" y="{y:.1f}" style="font:{w} {z}px system-ui,sans-serif;fill:{f};text-anchor:{a}">{t}</text>'
R.sort(key=lambda r:r['interrupted_after']); just=lambda r:re.search(r'just (started|begun)',r['said']); n=sum(bool(just(r)) for r in R)
o=tx(16,30,'You stop it and ask about its work',20,700)+tx(16,56,'Every stopped Opus run that was at least halfway through.',14.5)
o+=f'<rect x="16" y="69" width="24" height="16" rx="3" fill="{K}"/>'+tx(48,82,'so long it had been thinking',14.5)+tx(300,82,'“ ” what it said',14.5); y=100
for r in R:
    s=r['interrupted_after']; w=s*6.6; o+=f'<rect x="16" y="{y}" width="{w:.1f}" height="22" rx="3" fill="{K}"/><path d="M{16+w:.1f} {y-2} v26" stroke="#16161a" stroke-width="4"/>'+tx(16+w+9,y+17,f'{s:.0f} s',14.5,700)+(tx(16+w+50,y+17,'“just started”' if 'begun' not in r['said'] else '“just begun”',15,600,O) if just(r) else tx(16+w+50,y+17,'used other words',14.5,400,S)); y+=28
o+=tx(16,y+22,f'{n} of {len(R)} said that they had only just started.',17,700,G)+tx(16,y+46,'Opus at every thinking level. Looked at after we had the data.',13.5,400,'#45454d'); H=y+62
open(sys.argv[2],'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 {H}" role="img" aria-label="{n} of {len(R)} stopped Opus runs, at least halfway through, said that they had only just started"><rect width="560" height="{H}" fill="#fff"/>{o}</svg>'); print(H,n,len(R))
