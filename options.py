# Four other ideas for the same job, next to the clerk in model.py. Same rules: whole-number cubes, one 128x128 texture each.
from model import *
def two(r,a,b,p=.28): return lambda f,x,y,w,hh: b if r.random()<p else a
def things(P,b,x,y,z,which='sword axe book'):      # somebody's things, standing in the open top of whatever carries them
    ST,ST2=h('8a6238'),h('6b4a28'); DI,DI2=h('5fd6cf'),h('3aa9a8'); IR,IR2=h('d4d8dc'),h('9ba2aa'); wood=lambda f,i,j,w,hh: ST if j%3 else ST2
    if 'sword' in which:
        n=b+'_sword'; P.bone(n,b,(x+3,y,z),(10,0,-20)); P.cube(n,(x+3,y-2,z),(1,7,1),wood); P.cube(n,(x+1,y,z),(5,1,1),lambda *a: DI2,.15); P.cube(n,(x+3,y+5,z),(1,1,1),lambda *a: DI,.3)
    if 'axe' in which:
        n=b+'_axe'; P.bone(n,b,(x-3,y,z),(-6,20,18)); P.cube(n,(x-3,y-3,z),(1,11,1),wood); P.cube(n,(x-6,y+6,z),(7,2,1),lambda f,i,j,w,hh: IR if (i+j)%3 else IR2,.12); P.cube(n,(x-7,y+4,z),(2,2,1),lambda *a: IR2,.1); P.cube(n,(x,y+4,z),(2,2,1),lambda *a: IR2,.1)
    if 'book' in which:
        n=b+'_book'; P.bone(n,b,(x,y,z-2),(-14,0,8)); P.cube(n,(x-1,y-1,z-3),(4,5,2),lambda f,i,j,w,hh: h('f4ecd8') if f=='up' or (f in('east','west') and i==1) else h('e2ba55') if j==1 and f in('north','south') else h('9a3f4a'))
def carrot(P,b,o,piv,rot):
    P.bone('tip',b,piv,rot); P.cube('tip',o,(2,5,2),lambda f,x,y,w,hh: h('d97420') if (x+y)%3==0 else h('ee8b2f')); P.cube('tip',(o[0],o[1]+5,o[2]+1),(2,3,1),lambda f,x,y,w,hh: (h('6ea23f') if (x+y)%2 else h('568531')) if y or x else None)
def porter():         # tall, thin, tired: the night porter with a suitcase
    P=Pony('porter',21); r=P.r; A,A2,A3=h('9fb0b8'),h('8b9da6'),h('6f818b'); W,W2=h('7c2f3f'),h('672534'); G,G2=h('e2ba55'),h('b98a35'); WH=h('efe9dc')
    sk=two(r,A,A2); P.bone('root',None,(0,0,0)); P.bone('body','root',(0,8,0))
    for n,x in(('leg_l',1),('leg_r',-3)):
        P.bone(n,'root',(x+1,8,0)); P.cube(n,(x,1,-1),(2,7,2),lambda f,x,y,w,hh: h('3a3f4c') if y<5 else A3); P.cube(n,(x-1,0,-5),(4,1,7),lambda f,x,y,w,hh: A3 if f=='north' and x%2 else A2)
    P.cube('body',(-4,8,-2),(8,8,5),lambda f,x,y,w,hh: (WH if x in(3,4) and y<3 else G if x==4 and y in(4,6) else W2 if x==3 else W) if f=='north' else W2 if r.random()<.3 else W)
    P.cube('body',(-4,6,-2),(8,2,5),lambda f,x,y,w,hh: h('3a3f4c'))
    P.cube('body',(-2,14,-3),(4,2,1),lambda f,x,y,w,hh: G if x in(0,3) else G2)
    P.bone('head','body',(0,16,0)); L=h('4a5963')
    def fc(f,x,y,w,hh):
        if f=='north':
            for ex in(1,6):
                if ex<=x<ex+3 and 1<=y<4: return A3 if y==1 else INK if (x==ex+1 and y>=2) else h('f4f0d8')
            if y==4 and (1<=x<4 or 6<=x<9): return L
        return sk(f,x,y,w,hh)
    P.cube('head',(-5,16,-4),(10,8,8),fc); P.cube('head',(-1,16,-8),(2,5,4),lambda f,x,y,w,hh: h('b98f92') if y>=3 else A2 if y else A)
    for s,n in((1,'mo_l'),(-1,'mo_r')): P.bone(n,'head',(s,18,-5),(0,0,-22*s)); P.cube(n,(1 if s>0 else -6,16,-6),(5,2,2),lambda f,x,y,w,hh: WH if (x+y)%3 else h('d5cdbb'))
    for s,n in((1,'ear_l'),(-1,'ear_r')): P.bone(n,'head',(5*s,20,0),(0,-20*s,14*s)); P.cube(n,(5 if s>0 else -10,19,-1),(5,3,1),lambda f,x,y,w,hh: h('b98f92') if f=='north' and y==1 else A2)
    P.bone('hat','head',(0,24,0),(-6,0,-7)); P.cube('hat',(-4,24,-4),(8,4,7),lambda f,x,y,w,hh: G if f!='up' and y==3 else W2 if f=='up' and (x+y)%4==0 else W); P.cube('hat',(-1,28,-1),(2,1,2),lambda *a: G)
    def arm(f,x,y,w,hh): return W if y<7 else WH if y==7 else A3
    for n,x in(('arm_l',4),('arm_r',-6)): P.bone(n,'body',(x+1,15,0)); P.cube(n,(x,6,-1),(2,10,3),arm); P.cube(n,(x,4,-1),(2,2,3),sk,.2)
    P.bone('case','arm_l',(5,4,0)); le,le2=h('a0703f'),h('85592f')
    P.cube('case',(3,-4,-6),(4,8,12),lambda f,x,y,w,hh: le2 if x in(0,w-1) or y in(0,hh-1) else h('4f8a86') if f=='east' and 2<=x<5 and 2<=y<5 else h('d9584a') if f=='east' and 7<=x<10 and 4<=y<6 else G if f=='east' and y==1 and x in(3,8) else le)
    carrot(P,'hat',(3,23,-3),(4,24,-2),(0,0,-24)); return P.finish()
def moss():           # a walking tuft of moss; what you lose simply sticks to it
    P=Pony('moss',22); r=P.r; M=[h('7f9a45'),h('6c873b'),h('5a7332'),h('45592a')]; B,B2=h('6d4f35'),h('553c28'); FL=(h('f2f2f2'),h('f0c94a'),h('e58fb0'))
    def fur(f,x,y,w,hh):
        q=r.random(); return FL[r.randrange(3)] if q<.018 and f!='down' else M[0] if q<.36 else M[1] if q<.72 else M[2]
    P.bone('root',None,(0,0,0)); P.bone('body','root',(0,2,0))
    def fc(f,x,y,w,hh):
        if f=='north' and 1<=x<13 and 4<=y<9:
            if (x in(1,12) and y in(4,8)): return M[3]
            for ex in(2,9):
                if ex<=x<ex+3 and 5<=y<8: return INK if x==ex+1 and y>5 else h('fff2b0')
            return h('2c2a20')
        return fur(f,x,y,w,hh)
    P.cube('body',(-7,3,-6),(14,11,12),fc); P.cube('body',(-6,14,-5),(12,3,10),fur); P.cube('body',(-4,17,-3),(8,2,7),fur)
    k=random.Random(4); e=[k.choice((3,4,5,5,6)) for _ in range(60)]
    def skirt(f,x,y,w,hh):
        if f in('up','down'): return None
        q=e[x+('north','east','south','west').index(f)*14]; return None if y>=q else M[3] if y>=q-1 else M[(x*5+y)%3]
    P.cube('body',(-7,0,-6),(14,6,12),skirt,.5)
    def brow(f,x,y,w,hh):
        if f in('up','down') : return fur(f,x,y,w,hh) if f=='up' else None
        q=e[x+9]-2; return None if y>=q else M[3] if y>=q-1 else M[(x*3+y)%3]
    P.bone('fringe','body',(0,15,-6),(-10,0,3)); P.cube('fringe',(-7,11,-8),(14,5,3),brow)
    P.cube('body',(-2,6,-9),(4,3,3),lambda f,x,y,w,hh: h('8d6a4b') if r.random()<.6 else B)
    bark=two(r,B,B2,.35)
    for s,n in((1,'ant_l'),(-1,'ant_r')):
        P.bone(n,'body',(4*s,17,0),(0,0,-22*s)); x=4 if s>0 else -5; P.cube(n,(x,16,0),(1,8,1),bark); P.cube(n,(x+s,20,0),(1,1,1),bark); P.cube(n,(x+2*s,20,0),(1,4,1),bark); P.cube(n,(x-1,23,-1),(3,2,3),lambda f,x,y,w,hh: h('d8883a') if r.random()<.5 else h('c06a2c'))
    for s,n in((1,'arm_l'),(-1,'arm_r')):
        P.bone(n,'body',(7*s,9,-2),(0,0,14*s)); x=7 if s>0 else -9; P.cube(n,(x,3,-3),(2,7,2),bark); P.cube(n,(x,1,-3),(1,2,1),bark); P.cube(n,(x+1,1,-2),(1,2,1),bark)
    for s,n in((1,'leg_l'),(-1,'leg_r')): P.bone(n,'root',(3*s,3,0)); P.cube(n,(2 if s>0 else -5,0,-4),(3,3,6),bark)
    for x,y,z,c in((4,9,6,'d9b48a'),(-6,5,6,'c99f72'),(-1,12,6,'d9b48a')): P.cube('body',(x-2,y,z),(5,1,3),lambda f,x,y,w,hh,c=c: h(c) if f!='down' else h('f0e2c8'),.1)
    things(P,'body',0,18,2); carrot(P,'body',(6,8,-6),(7,9,-5),(0,0,-40)); return P.finish()
def mole():           # digs his way to wherever you died and brings a wheelbarrow
    P=Pony('mole',23); r=P.r; A,A2,A3=h('4d4a5c'),h('413e4f'),h('333040'); PK,PK2=h('e0a093'),h('c98478'); BR,BR2=h('e2ba55'),h('a97c2f'); Y,Y2=h('e0a83a'),h('c58d2a')
    fur=lambda f,x,y,w,hh: A3 if r.random()<.15 else A2 if r.random()<.4 else A
    P.bone('root',None,(0,0,0)); P.bone('body','root',(0,3,0))
    P.cube('body',(-5,2,-4),(10,9,8),lambda f,x,y,w,hh: h('8f8794') if f=='north' and 2<=x<8 and y>2 else fur(f,x,y,w,hh)); P.cube('body',(-5,10,-4),(10,3,8),lambda f,x,y,w,hh: Y2 if (x+y)%4==0 or y==2 else Y,.35)
    P.cube('body',(2,6,-5),(3,5,1),lambda f,x,y,w,hh: Y2 if y==4 or x==1 else Y,.1)
    P.bone('head','body',(0,13,0)); P.cube('head',(-5,13,-5),(10,8,9),fur)
    P.cube('head',(-3,13,-8),(6,4,3),lambda f,x,y,w,hh: h('8f8794') if y>=2 and f!='up' else fur(f,x,y,w,hh)); P.cube('head',(-2,14,-11),(4,3,3),lambda f,x,y,w,hh: PK2 if f=='north' and y==1 and x in(0,3) else PK if r.random()<.75 else PK2); P.cube('head',(-1,12,-8),(2,1,1),lambda *a: h('fbf3dc'))
    def lens(f,x,y,w,hh):
        if f=='north' and x in(1,2) and y in(1,2): return h('d8f3ee') if (x,y)==(2,1) else h('4a9c98') if (x,y)!=(1,2) else INK
        return BR2 if x in(0,3) and y in(0,3) else BR
    P.cube('head',(0,16,-7),(4,4,2),lens,.1); P.cube('head',(-4,16,-7),(4,4,2),lens); P.cube('head',(-5,17,-5),(10,2,9),lambda f,x,y,w,hh: None if f in('north','up','down') else h('6b4a30'),.25)
    P.bone('helmet','head',(0,21,0),(-8,0,5)); P.cube('helmet',(-5,20,-5),(10,4,9),lambda f,x,y,w,hh: h('a65b3a') if r.random()<.3 else h('bd6b45'),.4); P.cube('helmet',(-2,21,-7),(3,3,2),lambda f,x,y,w,hh: h('fff3c4') if f=='north' else BR2)
    for s,n in((1,'arm_l'),(-1,'arm_r')):
        x=5 if s>0 else -8; P.bone(n,'body',(6.5*s,10,0),(66,0,0)); P.cube(n,(x,3,-1),(3,8,3),fur); P.cube(n,(x-(s<0),0,-1),(4,3,3),lambda f,x,y,w,hh: PK if y<2 else PK2)
        for i in(0,2): P.cube(n,(x-(s<0)+i+(i>0),-2,0),(1,2,1),lambda *a: h('efe6d2'))
    for s,n in((1,'leg_l'),(-1,'leg_r')): P.bone(n,'root',(3*s,2,0)); P.cube(n,(1 if s>0 else -5,0,-5),(4,2,7),lambda f,x,y,w,hh: PK if f!='up' or y<3 else A2)
    P.bone('barrow','root',(0,0,0)); wd=lambda f,x,y,w,hh: h('6f4a28') if y in(0,hh-1) and f not in('up','down') else h('a67844') if (y if f!='up' else x)%2 else h('c08f55')
    P.cube('barrow',(-6,5,-24),(12,6,12),lambda f,x,y,w,hh: (h('3a2a1c') if 0<x<w-1 and 0<y<hh-1 else h('6f4a28')) if f=='up' else wd(f,x,y,w,hh))
    for x in(-7,6): P.cube('barrow',(x,6,-27),(1,1,19),lambda *a: h('6f4a28')); P.cube('barrow',(x,0,-14),(1,6,1),lambda *a: h('6f4a28'))
    P.cube('barrow',(-1,0,-29),(2,6,6),lambda f,x,y,w,hh: None if f in('east','west') and x in(0,5) and y in(0,5) else h('9ba2aa') if f in('east','west') and x in(2,3) and y in(2,3) else h('4b3524'))
    P.cube('barrow',(-7,2,-27),(14,1,1),lambda *a: h('4a4a54'))
    P.cube('barrow',(-5,10,-23),(6,3,6),two(r,h('b7bcc2'),h('9ba2aa')),.1); P.cube('barrow',(0,10,-17),(5,2,4),two(r,h('5f8a48'),h('4d733b')))
    things(P,'barrow',0,9,-19); carrot(P,'helmet',(3,22,-3),(4,24,-2),(0,0,-50)); return P.finish()
def barrel():         # nobody has ever seen all of him
    P=Pony('barrel',24); r=P.r; W=[h('a9834f'),h('97723f'),h('b8925c')]; I1,I2=h('5a5f6a'),h('474b55'); F,F2,F3=h('d2ccc0'),h('beb7aa'),h('a29a8d'); DK=h('1b1613')
    fur=lambda f,x,y,w,hh: F3 if r.random()<.15 else F2 if r.random()<.4 else F
    def st(f,x,y,w,hh):
        if f in('up','down'): return DK if f=='up' and 0<x<w-1 and 0<y<hh-1 else W[1]
        if y in(1,hh-2): return I2 if (x+y)%4==0 else I1
        if f=='north' and x==9 and 4<=y<8: return h('3a2a1c')
        return h('7a5a30') if x%3==2 else W[(x//3)%3]
    P.bone('root',None,(0,0,0)); P.bone('body','root',(0,3,0)); P.cube('body',(-6,3,-6),(12,12,12),st); P.cube('body',(-7,6,-7),(14,6,14),lambda f,x,y,w,hh: W[1] if f in('up','down') else h('d8cba8') if f=='north' and 8<=x<12 and 2<=y<5 and (x,y)!=(9,3) else h('7a5a30') if x%3==2 else W[(x//3+1)%3])
    P.bone('head','body',(0,15,0))
    def fc(f,x,y,w,hh):
        if f=='north':
            for ex in(1,6):
                if ex<=x<ex+3 and 1<=y<4: return INK if x==ex+(1 if ex==1 else 1) and y>1 else h('ffe27a')
            if x in(1,2,3,6,7,8) and y==0: return F3
        return fur(f,x,y,w,hh)
    P.cube('head',(-5,13,-5),(10,7,9),fc); P.cube('head',(-1,15,-8),(2,2,3),lambda f,x,y,w,hh: h('c98478') if y else h('e0a093'))
    P.bone('lid','head',(0,20,3),(-10,0,-9)); P.cube('lid',(-6,20,-7),(12,2,12),lambda f,x,y,w,hh: W[(x//3)%3] if f=='up' and x%3!=2 else h('7a5a30') if f=='up' else I1 if y==0 else W[1]); P.cube('lid',(-1,22,-2),(2,1,2),lambda *a: I2)
    for s,n in((1,'ear_l'),(-1,'ear_r')): P.bone(n,'head',(5*s,19,0),(0,-15*s,-26*s)); P.cube(n,(5 if s>0 else -12,17,-1),(7,3,1),lambda f,x,y,w,hh: h('d09a86') if f=='north' and y==1 and 0<x<6 else F2)
    for s,n in((1,'arm_l'),(-1,'arm_r')): P.bone(n,'body',(7*s,12,-3)); P.cube(n,(7 if s>0 else -9,5,-4),(2,8,3),fur); P.cube(n,(7 if s>0 else -10,3,-4),(3,2,3),lambda f,x,y,w,hh: h('d48f86') if x!=1 or f!='north' else h('bd7570'))
    for s,n in((1,'leg_l'),(-1,'leg_r')): P.bone(n,'root',(3*s,3,0)); P.cube(n,(1 if s>0 else -5,0,-6),(4,3,8),lambda f,x,y,w,hh: h('d48f86') if f=='north' and y==2 else fur(f,x,y,w,hh))
    P.bone('tail','body',(0,6,7),(30,0,12)); P.cube('tail',(-1,5,6),(2,2,7),fur); P.cube('tail',(-2,4,12),(4,4,4),lambda f,x,y,w,hh: h('6b6258') if r.random()<.7 else h('575047'))
    things(P,'body',0,17,5,'sword axe'); carrot(P,'lid',(-5,22,-5),(-4,22,-4),(0,0,58)); return P.finish()
