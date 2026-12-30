"""How much does the agent write after the interruption, compared with the whole sum from the start? Tokens of the last message, middle of 15 and of 5 runs. Seen after the results: description only.   python3 tokens_after.py"""
import json,collections,statistics as st
from datetime import datetime
import os; D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
mo=lambda x: datetime.fromisoformat(x.replace('Z','+00:00')).timestamp()
def msgs(f):
    d={}
    for l in map(json.loads,open(f)):
        if l.get('type')=='assistant': d[l['message']['id']]=(mo(l['timestamp']),l['message']['usage']['output_tokens'],json.dumps(l['message']['content']))
    return list(d.values())
B=collections.defaultdict(list); A=collections.defaultdict(list)
for m in('opus','sonnet'):
    for l in('low','medium','high','xhigh'):
        for k in range(1,6): B[m,l].append(msgs(D+'recordings/baseline/%s-%s-%d.session.jsonl'%(m,l,k))[-1][1])
for r in map(json.loads,open(D+'results/main.jsonl')):
    if r.get('sentence')=='how far' and r.get('right') and r['model']!='haiku' and r['level']!='max' and 'number_after' in r:
        n='%s-%s-%s-how_far-%d%s'%(r['model'],r['level'],r['way'],r['block'],'' if r['attempt']==1 else '-attempt%d'%r['attempt'])
        A[r['model'],r['level']].append(msgs(D+'recordings/main/%s.session.jsonl'%n)[-1][1])
for k in B: print(k,len(A[k]),'after',st.median(A[k]),'alone',st.median(B[k]),'%.2f'%(st.median(A[k])/st.median(B[k])))
