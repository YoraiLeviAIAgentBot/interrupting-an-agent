# Nine drawn scenes: somebody cuts in on an agent.    python3 scenes.py FOLDER       Drawings of ideas, no measurements.
import sys
INK='#2a2a35'; SK=('#f1c9a5','#8d5a3c','#d9a47a','#5c3a28')
def tx(x,y,t,z=16,w=400,f='#16161a',a='start'): return f'<text x="{x:.1f}" y="{y:.1f}" style="font:{w} {z}px system-ui,sans-serif;fill:{f};text-anchor:{a}">{t}</text>'
def R(x,y,w,h,f,r=0,m=''): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" {m}/>'
def C(x,y,r,f,m=''): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" {m}/>'
def P(d,f='none',m=''): return f'<path d="{d}" fill="{f}" {m}/>'
def L(d,c=INK,w=4): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def G(x,y,s,body): return f'<g transform="translate({x} {y}) scale({s})">{body}</g>'
def person(x,y,s,shirt,skin,hair,talk=True,arm=''):       # head and shoulders, seen from the front; the origin is the chin
    b=P('M-46 78 Q-46 18 0 16 Q46 18 46 78z',shirt)+R(-9,-4,18,26,skin,8)+C(0,-24,27,skin)+P('M-28 -26 Q-30 -56 0 -56 Q30 -56 28 -26 Q20 -42 0 -42 Q-20 -42 -28 -26z',hair)+C(-9,-24,3,INK)+C(9,-24,3,INK)
    return G(x,y,s,b+(P('M-8 -13 Q0 2 8 -13z','#7a2323') if talk else L('M-7 -11 Q0 -6 7 -11',INK,2.5))+arm)
def bot(x,y,s,col,think=False,ears=False,eyes=INK):       # an agent: a friendly head
    b=L('M0 -52 v-12',INK,4)+C(0,-68,6,col)+R(-34,-52,68,52,col,16)+R(-26,-42,52,30,'#fff',10)+C(-11,-27,4.5,eyes)+C(11,-27,4.5,eyes)+P('M-24 40 Q-24 6 0 6 Q24 6 24 40z',col)
    if think: b+=C(38,-66,5,'#fff')+C(50,-80,8,'#fff')+R(44,-122,74,34,'#fff',17)+''.join(C(64+i*17,-105,4.5,'#8a8a96') for i in range(3))
    if ears: b+=L('M46 -40 q10 12 0 26 M56 -48 q18 20 0 42','#0b6b3a',4)
    return G(x,y,s,b)
def bubble(x,y,t,tipx,tipy,z=17):
    w=9.9*len(t)*z/17+34; c=min(max(tipx,x+24),x+w-24)
    return P(f'M{c-11:.0f} {y+30} L{tipx} {tipy} L{c+11:.0f} {y+30}z','#fff')+R(x,y,round(w),38,'#fff',14)+tx(x+w/2,y+25,t,z,700,INK,'middle')
def strip(does): return R(0,262,560,58,'#fff')+R(16,276,250,28,'#d9d9e0',4)+tx(141,295,'agent: '+does,15,600,a='middle')+R(266,276,278,28,'#f6f6f8',4,'stroke="#8a8a96" stroke-width="1.5" stroke-dasharray="6 5"')+tx(405,295,'stop it, or let it finish?',15,700,'#c2410c','middle')+P('M263 268 h6 v44 h-6z','#16161a')
def call():
    b=R(0,0,560,262,'#24395f')+C(470,40,120,'#2d4673')+C(60,240,110,'#2d4673')
    b+=''.join(L(f'M190 {150-h} v{2*h}','#8fb4f0',7) if 0 else L(f'M{196+i*16} {160-h} v{2*h}','#8fb4f0',7) for i,h in enumerate((8,20,34,16,28,10,22)))
    b+=person(96,176,1.05,'#f0a35e',SK[0],'#5b3a22')+L('M66 146 Q66 112 96 112 Q126 112 126 146','#e8e8f0',6)+R(58,142,14,24,'#e8e8f0',6)+R(120,142,14,24,'#e8e8f0',6)
    return b+bot(326,222,.8,'#7fc8a9',True)+bot(446,140,.62,'#f2c14e',True)+bot(500,226,.72,'#e78a8a',ears=True)+bubble(34,24,'“Wait, I meant something else.”',100,92)
def code():
    b=R(0,0,560,262,'#f3e3cf')+R(0,206,560,56,'#b9835a')+R(238,62,220,136,'#2a2a35',10)+R(248,72,200,112,'#1b2440',4)+P('M226 198 h244 l14 12 h-272z','#8a8a96')
    for i,(a,w,c) in enumerate(((0,70,'#8fb4f0'),(14,96,'#7fc8a9'),(14,60,'#f2c14e'),(28,84,'#e78a8a'),(14,40,'#8fb4f0'))): b+=R(260+a,84+i*19,w,8,c,4)
    b+=bot(412,166,.55,'#7fc8a9',True)
    b+=R(490,158,34,42,'#d9534f',5)+L('M524 168 q14 8 0 22','#d9534f',5)+L('M500 148 q5 -8 0 -16 M512 148 q5 -8 0 -16','#fff',3)
    return b+person(120,176,1.1,'#4f7cac',SK[1],'#1d1613')+bubble(30,22,'“Use the other file.”',122,90)
def car():
    b=R(0,0,560,262,'#bfe3f5')+C(50,60,28,'#ffd45e')+P('M0 170 Q90 96 190 160 Q300 84 420 156 Q500 116 560 150 V262 H0z','#8cc084')+P('M0 192 Q150 150 300 190 Q440 160 560 186 V262 H0z','#6fab6b')+R(0,204,560,58,'#54545f')+''.join(R(16+i*92,230,50,6,'#fff',2) for i in range(6))
    b+=R(448,112,8,94,'#77777f')+R(404,74,98,54,'#1f6fb5',6)+R(418,82,24,32,'#fff',4)+R(422,87,16,11,'#1f6fb5')+L('M442 92 q10 2 8 14 v6','#fff',3)+L('M464 112 v-26 M464 86 l-8 9 M464 86 l8 9','#fff',4)
    b+=P('M96 208 Q92 172 124 168 L156 134 Q160 130 168 130 H258 Q268 130 274 138 L300 168 Q334 172 334 208z','#e4573d')+P('M142 166 L166 142 H204 V166z','#e9f6fc')+P('M214 142 H256 L280 166 H214z','#e9f6fc')+C(148,210,24,INK)+C(148,210,10,'#d9d9e0')+C(284,210,24,INK)+C(284,210,10,'#d9d9e0')
    b+=C(234,155,11,SK[2])+P('M222 155 Q222 142 234 142 Q246 142 246 153 Q236 147 222 155z','#33241c')
    return b+bubble(92,14,'“Is there a petrol station on the way?”',236,138)
def phone():
    b=R(0,0,280,262,'#fbe0dc')+R(280,0,280,262,'#dcebf5')+L('M280 0 V262','#fff',8)
    b+=person(96,184,1.1,'#a45ca8',SK[2],'#7a3b1d')+R(124,136,17,40,INK,5)+L('M150 214 Q152 184 136 172',SK[2],13)
    b+=R(446,168,96,8,'#a9805c')+R(452,122,40,46,'#d9a066',3)+R(468,122,8,46,'#c2410c')+R(498,132,38,36,'#d9a066',3)+R(513,132,8,36,'#1f5fbf')+tx(472,192,'A',16,700,a='middle')+tx(517,192,'B',16,700,a='middle')
    b+=bot(362,206,.95,'#6d9bd1',True)+L('M326 184 Q322 128 362 130 Q402 128 398 184',INK,5)
    return b+bubble(22,24,'“Sorry, I meant the other order.”',96,96)
def kitchen():
    b=R(0,0,560,262,'#fff1cf')+''.join(R(i*56,0,54,38,'#f8dc9a') for i in range(10))+R(0,196,560,66,'#c98b5b')+R(0,190,560,10,'#a96f45')
    b+=R(232,150,150,40,'#4a4a55',6)+''.join(C(256+i*34,172,6,'#d9d9e0') for i in range(4))+P('M246 124 h108 q4 26 -20 26 h-68 q-24 0 -20 -26z',INK)+L('M354 130 h48',INK,9)+''.join(L(f'M{274+i*26} 112 q8 -12 0 -24 q-8 -12 0 -24','#c9b48a',4) for i in range(3))+''.join(P(f'M{266+i*22} 124 q8 -12 16 0z','#e3a6c9') for i in range(4))
    b+=R(448,84,86,104,INK,8)+R(455,92,72,88,'#fff',4)+bot(484,168,.6,'#f2a65a')+R(492,96,32,18,'#e8e8f0',9)+''.join(C(500+i*8,105,2.6,'#8a8a96') for i in range(3))+C(494,120,3,'#e8e8f0')
    b+=C(198,176,15,'#c77ba6')+L('M198 161 v-9','#7a9a4a',4)
    return b+person(104,186,1.12,'#fff',SK[3],'#fff',arm=C(-20,-64,16,'#fff')+C(0,-72,19,'#fff')+C(20,-64,16,'#fff')+R(-27,-60,54,16,'#fff'))+bubble(14,10,'“How long do the onions still need?”',112,86)
def game():
    b=R(0,0,560,262,'#3b2a5e')+''.join(C(x,y,2.5,'#fff') for x,y in((30,90),(90,40),(170,110),(250,86),(330,28),(420,96),(520,30),(480,130),(60,150)))+C(500,60,24,'#f7e08a')+P('M0 190 L70 128 L130 190 L210 110 L300 196 L390 140 L470 196 L560 150 V262 H0z','#533c80')+R(0,212,560,50,'#4f9d69')+''.join(R(i*40,212,20,8,'#6cc388') for i in range(14))
    b+=P('M392 214 Q380 150 432 140 L424 112 L450 130 Q470 122 486 136 L506 116 L502 146 Q548 170 536 214z','#d9534f')+C(448,152,7,'#fff')+C(448,152,3,INK)+C(476,152,7,'#fff')+C(476,152,3,INK)+P('M432 172 h58 l-8 14 l-8 -10 l-9 12 l-9 -12 l-9 12 l-8 -10z','#fff')+P('M418 178 q-28 -8 -48 8 q22 0 18 14 q18 -4 30 -10z','#ffb347')
    b+=person(150,176,.72,'#4fa3d9',SK[0],'#c9722b')+L('M164 230 l14 18 M140 230 l-20 14','#2f4f7a',11)+L('M118 206 l-22 -12',SK[0],9)
    return b+bot(268,216,.68,'#9ad0f5',True)+bubble(56,34,'“Forget it, run!”',150,104,19)
def team():
    b=R(0,0,560,262,'#d7f0e6')+C(280,300,190,'#a9dcc6')+R(120,206,320,16,'#7a5b43',8)
    b+=bot(118,196,1,'#e78a8a')+bot(436,196,1,'#6d9bd1',True)+bot(280,186,.8,'#f2c14e')
    b+=R(184,176,40,30,'#fff',3)+L('M190 184 h26 M190 191 h20 M190 198 h24','#a9a9b3',2.5)+R(334,176,40,30,'#fff',3)+L('M340 184 h26 M340 191 h20 M340 198 h24','#a9a9b3',2.5)+L('M202 182 l10 14 M212 182 l-10 14','#c2410c',3.5)
    return b+bubble(24,26,'“I found a mistake in your part.”',122,120)
def robot():
    b=R(0,0,560,262,'#e8e4dc')+R(0,214,560,48,'#c9c2b4')
    for x in(300,428):
        b+=R(x,40,8,176,'#5c6b7a')+R(x+108,40,8,176,'#5c6b7a')+''.join(R(x,y,116,8,'#5c6b7a') for y in(84,146,208))
        b+=R(x+16,54,38,30,'#d9a066')+R(x+62,48,40,36,'#c98b5b')+R(x+14,112,44,34,'#c98b5b')+R(x+66,118,34,28,'#d9a066')+(R(x+18,174,40,34,'#d9a066')+R(x+64,180,38,28,'#e4573d'))
    b+=R(212,196,96,24,'#2a6f97',8)+C(230,222,11,INK)+C(290,222,11,INK)+L('M260 196 v-40 l54 -26','#2a6f97',12)+R(308,108,42,36,'#e4573d',3)+bot(256,170,.62,'#f2c14e')
    return b+person(92,186,1.1,'#e98b2a',SK[1],'#ffd45e',arm=L('M44 40 L80 -8',SK[1],14))+bubble(30,24,'“Wait, not that one!”',98,96)
def night():
    b=R(0,0,560,262,'#141b33')+R(28,54,110,112,'#2b3a69',6)+C(104,88,19,'#f7e9b0')+C(96,83,17,'#2b3a69')+C(52,140,2.5,'#fff')+C(66,82,2.5,'#fff')+C(48,102,2,'#fff')+L('M83 54 v112 M28 110 h110','#0d1226',5)
    for i,x in enumerate((372,434,496)):
        b+=R(x,60,54,150,'#2f3650',5)+''.join(R(x+6,70+j*22,42,14,'#1c2238',3)+C(x+40,77+j*22,3.5,'#ff5a4f' if (i+j)%3==0 else '#7fe3a0') for j in range(6))
    b+=R(0,210,560,52,'#0d1226')+bot(246,204,1.05,'#8fb4f0',True)
    b+=P('M160 176 q0 -26 18 -26 q18 0 18 26 l6 8 h-48z','#ffd45e')+C(178,190,6,'#ffd45e')+L('M150 150 q-8 10 -4 22 M206 150 q8 10 4 22','#ff5a4f',4)
    return b+bubble(148,12,'“Alarm!” Then twenty more.',184,142)
D=dict(call=(call,'is thinking','A person with a headset and three agents on one voice line. Two of the agents are thinking'),programming=(code,'works out a change','A person at a laptop, an agent works on the program'),car=(car,'plans a new route','A car on a road before a sign for a petrol station'),phone=(phone,'checks a refund','A customer on the phone, an agent with a headset, and two parcels, A and B'),kitchen=(kitchen,'rewrites the recipe','A cook, a pan with onions, and an agent on a tablet'),game=(game,'thinks out a plan','A player’s figure and its companion before a monster'),team=(team,'is deep in a thought','Three agents at one table, one has found a mistake'),robot=(robot,'plans its next move','A robot takes a box from a shelf, and a person calls out'),night=(night,'looks for the cause','An agent at night between servers, and an alarm bell'))
for name,(draw,does,alt) in D.items(): open(f'{sys.argv[1]}/scene-{name}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 320" role="img" aria-label="{alt}"><defs><clipPath id="c"><rect width="560" height="320" rx="12"/></clipPath></defs><g clip-path="url(#c)">{draw()}{strip(does)}</g></svg>')
