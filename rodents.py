# The rodents: a rat, a gopher and a pack rat. Same job, same rules for the shapes.
from options import *
PKN,PKN2=h('dc9a90'),h('c27f78'); TO=h('fbf3dc')
def rnd(col,inn=None):          # a round ear: corners cut off, pink inside
    def p(f,x,y,w,hh):
        if f in('north','south'):
            if x in(0,w-1) and y in(0,hh-1): return None
            if inn and f=='north' and 0<x<w-1 and 0<y<hh-1: return inn
        elif (y if f in('east','west') else x) in(0,(hh if f in('east','west') else w)-1): return None
        return col(f,x,y,w,hh)
    return p
def whisk(P,b,y,z,x0,c='b9afa3'):
    for s,n in((1,'wh_l'),(-1,'wh_r')): P.bone(n,b,(x0*s,y,z),(0,-18*s,8*s)); P.cube(n,(x0 if s>0 else -x0-4,y-1,z),(4,3,1),lambda f,x,y,w,hh: h(c) if f in('north','south') and y in(0,2) else None)
def rat():               # lean, hunched, seen everything; your things tied up in a spotted cloth on a stick
    P=Pony('rat',31); r=P.r; A,A2,A3=h('7d756e'),h('6c645e'),h('595250'); B=h('b8aca0'); G,G2,G3=h('56714c'),h('48603f'),h('394d33'); RD=h('b8433c')
    fur=lambda f,x,y,w,hh: A3 if r.random()<.14 else A2 if r.random()<.36 else A
    P.bone('root',None,(0,0,0)); P.bone('hips','root',(0,3,1))
    P.cube('hips',(-4,2,-3),(8,6,8),fur); P.bone('body','hips',(0,7,2),(14,0,0))
    def coat(f,x,y,w,hh):
        if f=='north': return (B if 3<=x<5 else h('e2ba55') if x==5 and y in(3,6) else G3 if x in(2,5) else G)
        if f in('east','west') and 2<=x<5 and 4<=y<7: return h('c9913f') if (x+y)%3 else h('e8d8a8')
        return G3 if y==hh-1 else G2 if r.random()<.3 else G
    P.cube('body',(-5,6,-3),(10,9,8),coat); P.cube('body',(-3,14,-4),(6,2,6),lambda f,x,y,w,hh: G3 if y else G2,.2)
    P.bone('head','body',(0,16,-1),(-10,0,0))
    def fc(f,x,y,w,hh):
        if f=='north':
            for ex in(0,5):
                if ex<=x<ex+3 and 2<=y<5: return WHT if (x,y)==(ex+1,2) else INK if y<4 or x==ex+1 else A3
            if y==1 and x in(0,1,2,5,6,7): return A3
        if f in('east','west') and y in(2,3) and (x==7 if f=='east' else x==0): return INK
        return fur(f,x,y,w,hh)
    P.cube('head',(-4,14,-6),(8,7,8),fc)
    P.cube('head',(-2,14,-11),(4,4,5),lambda f,x,y,w,hh: B if y>=2 and f!='up' else fur(f,x,y,w,hh)); P.cube('head',(-1,16,-12),(2,2,2),lambda f,x,y,w,hh: PKN if y==0 else PKN2,.1); P.cube('head',(-1,12,-10),(2,2,1),lambda f,x,y,w,hh: TO if x==0 else h('e8dcb8'))
    whisk(P,'head',15,-10,2)
    P.bone('ear_l','head',(3,20,-1),(0,-12,-24)); P.cube('ear_l',(2,19,-1),(6,6,1),rnd(fur,h('c98f86')))
    P.bone('ear_r','head',(-3,20,-1),(0,12,24)); e=rnd(fur,h('c98f86')); P.cube('ear_r',(-8,19,-1),(6,6,1),lambda f,x,y,w,hh: None if f in('north','south') and y<2 and (x if f=='north' else w-1-x)==4 else e(f,x,y,w,hh))
    sl=lambda f,x,y,w,hh: G2 if y<5 else h('8f9f7a') if y==5 else A2
    P.bone('arm_l','body',(6,14,0),(-12,0,6)); P.cube('arm_l',(5,6,-1),(3,9,3),sl); P.cube('arm_l',(5,4,-1),(3,2,3),lambda *a: PKN)
    P.bone('arm_r','body',(-6,14,0),(118,14,0)); P.cube('arm_r',(-8,7,-1),(3,8,3),sl); P.cube('arm_r',(-8,5,-1),(3,2,3),lambda *a: PKN)
    # the stick over his shoulder, and the bundle
    P.bone('stick','body',(-7,17,-6),(-26,-38,0)); P.cube('stick',(-7,17,-9),(1,1,22),lambda f,x,y,w,hh: h('8a6238') if (x+y)%3 else h('6b4a28'))
    dot=lambda f,x,y,w,hh: h('efe3c8') if x%3==1 and y%3==1 else RD if r.random()<.75 else h('a03832')
    P.bone('bundle','stick',(-7,17,11),(14,20,0)); P.cube('bundle',(-11,6,7),(9,8,9),dot); P.cube('bundle',(-10,5,8),(7,1,7),dot); P.cube('bundle',(-9,14,9),(5,2,5),dot); P.cube('bundle',(-10,16,11),(3,3,1),dot); P.cube('bundle',(-6,16,11),(3,3,1),dot)
    P.bone('swd','bundle',(-4,13,12),(0,0,-38)); P.cube('swd',(-5,10,12),(1,9,1),lambda f,x,y,w,hh: h('8a6238') if y%2 else h('6b4a28')); P.cube('swd',(-7,14,12),(5,1,1),lambda *a: h('3aa9a8'),.15); P.cube('swd',(-5,19,12),(1,1,1),lambda *a: h('5fd6cf'),.3)
    for s,n in((1,'leg_l'),(-1,'leg_r')): P.bone(n,'root',(3*s,3,0)); P.cube(n,(1 if s>0 else -5,1,-2),(4,4,6),fur); P.cube(n,(1 if s>0 else -5,0,-6),(4,1,8),lambda f,x,y,w,hh: PKN2 if f=='north' and x%2 else PKN)
    tl=lambda f,x,y,w,hh: PKN2 if (x if f in('east','west') else y)%3==0 else PKN
    P.bone('tail','hips',(0,3,5),(8,24,0)); P.cube('tail',(-1,2,4),(2,2,9),tl); P.bone('tail2','tail',(0,3,13),(-24,40,0)); P.cube('tail2',(-1,2,12),(1,1,9),tl,.2); P.bone('tail3','tail2',(0,3,21),(-40,40,0)); P.cube('tail3',(-1,2,20),(1,1,6),tl)
    carrot(P,'head',(-6,19,-4),(-4,20,-3),(-20,0,46)); return P.finish()
def gopher():            # keeps absolutely everything in his cheeks
    P=Pony('gopher',32); r=P.r; A,A2,A3=h('b98a55'),h('a67946'),h('8d6438'); C,C2=h('ead7b0'),h('dcc598')
    fur=lambda f,x,y,w,hh: A3 if r.random()<.12 else A2 if r.random()<.34 else A
    P.bone('root',None,(0,0,0)); P.bone('body','root',(0,3,0))
    P.cube('body',(-6,2,-5),(12,9,10),lambda f,x,y,w,hh: (C2 if r.random()<.25 else C) if f=='north' and 2<=x<10 and not (y==0 and x in(2,9)) else fur(f,x,y,w,hh)); P.cube('body',(-5,10,-4),(10,2,8),fur)
    P.bone('head','body',(0,11,0))
    def fc(f,x,y,w,hh):
        if f=='north':
            for ex,pu in((0,2),(9,9)):
                if ex<=x<ex+3 and 2<=y<5: return INK if ex+(1 if ex==0 else 0)<=x<ex+(3 if ex==0 else 2) and y>2 or (y==2 and x==ex+1) else h('fffbe8')
            if y==1 and (x<3 or x>8): return A3
            if y>=5 and 3<=x<9: return C
        return fur(f,x,y,w,hh)
    P.cube('head',(-6,11,-5),(12,9,10),fc)
    P.cube('head',(-2,14,-7),(4,2,3),lambda f,x,y,w,hh: h('5a3a2c') if y==0 or f=='up' else h('6d4836')); P.cube('head',(-2,9,-6),(4,5,1),lambda f,x,y,w,hh: C if y<2 else TO if x!=2 or f!='north' else h('d8c9a0'))
    # the cheeks
    ck=lambda f,x,y,w,hh: C2 if r.random()<.3 else C
    for s,n in((1,'ch_l'),(-1,'ch_r')):
        P.bone(n,'head',(4*s,12,-3)); P.cube(n,(3 if s>0 else -9,9,-8),(6,6,8),ck); P.cube(n,(9 if s>0 else -10,10,-7),(1,4,6),ck); P.cube(n,(4 if s>0 else -8,10,-9),(4,4,1),ck); P.cube(n,(3 if s>0 else -8,8,-7),(5,1,6),ck)
    W,W2=h('8a6238'),h('6b4a28'); wd=lambda f,x,y,w,hh: W if (x+y)%3 else W2; IR,IR2=h('d4d8dc'),h('9ba2aa')
    P.bone('pk','ch_l',(8,12,-4),(0,0,-28)); P.cube('pk',(7,12,-4),(9,1,1),wd,.1); P.cube('pk',(15,9,-4),(2,7,1),lambda f,x,y,w,hh: IR if (x+y)%3 else IR2,.12); P.cube('pk',(13,15,-4),(2,2,1),lambda *a: IR2,.1); P.cube('pk',(13,8,-4),(2,2,1),lambda *a: IR2,.1)
    P.bone('sw','ch_r',(-8,12,-4),(0,0,24)); P.cube('sw',(-15,12,-4),(7,1,1),wd,.1); P.cube('sw',(-12,10,-4),(1,5,1),lambda *a: h('3aa9a8'),.15); P.cube('sw',(-16,12,-4),(1,1,1),lambda *a: h('5fd6cf'),.3)
    for s,n in((1,'ear_l'),(-1,'ear_r')): P.bone(n,'head',(4*s,20,0),(0,0,-16*s)); P.cube(n,(3 if s>0 else -6,19,-1),(3,3,1),rnd(fur,PKN2))
    # he came up through your lawn and hasn't noticed
    P.bone('sod','head',(0,20,0),(-5,0,7)); gr,dr=(h('6fa345'),h('5f9139')),(h('80593d'),h('6b4a32')); k=random.Random(2); e=[k.choice((1,1,2)) for _ in range(40)]
    P.cube('sod',(-4,20,-4),(8,3,7),lambda f,x,y,w,hh: gr[r.random()<.35] if f=='up' or (f!='down' and y<e[x]) else dr[r.random()<.35])
    P.cube('sod',(-2,23,-2),(5,4,1),lambda f,x,y,w,hh: None if f in('up','down') or y<(2,0,3,1,2)[min(x,4)] else gr[(x+y)%2]); P.cube('sod',(2,23,0),(1,3,1),lambda *a: gr[1]); P.cube('sod',(1,25,-1),(3,2,3),lambda f,x,y,w,hh: h('f0c94a') if r.random()<.8 else h('e0a83a'))
    for s,n in((1,'arm_l'),(-1,'arm_r')): P.bone(n,'body',(5*s,9,-4),(46,0,-24*s)); P.cube(n,(4 if s>0 else -7,4,-5),(3,5,3),fur); P.cube(n,(4 if s>0 else -7,2,-5),(3,2,3),lambda f,x,y,w,hh: h('6d4836') if y==0 else h('efe6d2') if x%2==0 else h('6d4836'),.1)
    P.cube('body',(-1,5,-9),(2,2,5),lambda f,x,y,w,hh: h('ee8b2f') if (x+y)%3 else h('d97420')); P.cube('body',(-1,6,-12),(2,1,3),lambda f,x,y,w,hh: h('6ea23f') if (x+y)%2 else h('568531'))
    for s,n in((1,'leg_l'),(-1,'leg_r')): P.bone(n,'root',(3*s,2,0)); P.cube(n,(1 if s>0 else -6,0,-7),(5,2,8),lambda f,x,y,w,hh: h('6d4836') if f=='north' or (f=='up' and y<2) else A3)
    P.cube('body',(-1,2,5),(3,3,4),fur); return P.finish()
def packrat():           # swaps, never takes: always leaves you something in return
    P=Pony('packrat',33); r=P.r; A,A2,A3=h('a08a74'),h('8c7763'),h('756251'); C,C2=h('f1e9da'),h('e0d5c2'); W,W2,W3=h('a67844'),h('8a6238'),h('6b4a28'); BL,BL2=h('4d6d92'),h('3f5b7c')
    fur=lambda f,x,y,w,hh: A3 if r.random()<.12 else A2 if r.random()<.36 else A; wh=lambda: C2 if r.random()<.22 else C
    P.bone('root',None,(0,0,0)); P.bone('body','root',(0,3,0))
    P.cube('body',(-5,2,-4),(10,9,8),lambda f,x,y,w,hh: wh() if f=='north' and 1<=x<9 else (W3 if False else fur(f,x,y,w,hh)))
    P.cube('body',(-5,2,-4),(10,9,8),lambda f,x,y,w,hh: W3 if f in('north',) and x in(1,8) else None,.2)
    P.cube('body',(-4,10,-4),(8,2,7),lambda f,x,y,w,hh: h('d9a13c') if (x+y)%3 else h('c0862c'),.35)
    P.bone('head','body',(0,12,-1),(0,0,0))
    def fc(f,x,y,w,hh):
        if f=='north':
            for ex in(0,7):
                if ex<=x<ex+3 and 3<=y<6: return WHT if (x,y)==(ex+(0 if ex else 1),3) else INK
            if y>=6: return wh()
        if f in('east','west') and y>=6 and (x>4 if f=='east' else x<4): return wh()
        return fur(f,x,y,w,hh)
    P.cube('head',(-5,12,-6),(10,9,8),fc); P.cube('head',(-2,12,-9),(4,4,3),lambda f,x,y,w,hh: wh() if y>=1 and f!='up' else fur(f,x,y,w,hh)); P.cube('head',(-1,15,-10),(2,1,1),lambda *a: PKN,.2); P.cube('head',(-1,11,-9),(2,1,1),lambda *a: TO); whisk(P,'head',13,-8,2,'cfc4b2')
    for s,n in((1,'ear_l'),(-1,'ear_r')): P.bone(n,'head',(4*s,20,-1),(0,-10*s,-20*s)); P.cube(n,(2 if s>0 else -8,19,-1),(6,6,1),rnd(fur,PKN))
    # the pack: a wooden frame with half the village on it
    P.bone('pack','body',(0,5,4),(5,0,4)); wd=lambda f,x,y,w,hh: W2 if (x+y)%3 else W3
    for x in(-5,4): P.cube('pack',(x,3,5),(1,24,1),wd)
    P.cube('pack',(-6,3,5),(12,1,8),wd)
    P.cube('pack',(-5,4,6),(10,8,7),lambda f,x,y,w,hh: h('4a4a54') if f!='up' and y==3 else W3 if x in(0,w-1) or y in(0,hh-1) else h('e2ba55') if f=='south' and x in(4,5) and y==4 else W if y%2 else h('b98a52'))
    P.cube('pack',(-7,12,6),(14,4,4),lambda f,x,y,w,hh: (h('efe3c8') if (x+y)%2 else BL) if f in('east','west') else h('efe3c8') if x in(3,10) else BL2 if y%3==0 else BL)
    P.cube('pack',(-4,16,6),(7,6,6),lambda f,x,y,w,hh: h('f4ecd8') if f=='south' and 1<x<5 and 1<y<4 else h('5f8a48') if y!=2 else h('d8c08a')); P.cube('pack',(-3,22,7),(5,2,4),lambda f,x,y,w,hh: h('9a3f4a') if f=='up' else h('f4ecd8') if y==1 and f in('east','south') else h('86343f'))
    IR,IR2=h('b7bcc2'),h('9ba2aa'); P.cube('pack',(-3,24,7),(5,3,5),lambda f,x,y,w,hh: IR2 if (x+y)%3==0 else IR); P.cube('pack',(-3,23,7),(5,1,5),lambda f,x,y,w,hh: IR2 if f!='down' else None)
    P.bone('lan','pack',(7,12,8),(0,0,-4)); P.cube('lan',(6,6,7),(3,5,3),lambda f,x,y,w,hh: h('3c3d46') if f in('up','down') or y in(0,4) else h('fff0b8') if x==1 else h('ffd873')); P.cube('lan',(7,11,8),(1,2,1),lambda *a: h('3c3d46'))
    P.bone('pks','pack',(-6,8,9),(0,0,10)); P.cube('pks',(-7,4,9),(1,18,1),wd); P.cube('pks',(-11,20,9),(9,2,1),lambda f,x,y,w,hh: h('74e3da') if (x+y)%3 else h('45bdb8'),.12); P.cube('pks',(-12,18,9),(2,2,1),lambda *a: h('45bdb8'),.1); P.cube('pks',(-3,18,9),(2,2,1),lambda *a: h('45bdb8'),.1)
    # one hand out: a shiny button, for your trouble
    P.bone('arm_l','body',(5,10,-2),(14,0,12)); P.cube('arm_l',(5,4,-3),(3,7,3),fur); P.cube('arm_l',(5,2,-3),(3,2,3),lambda *a: PKN)
    P.bone('arm_r','body',(-5,10,-2),(82,20,0)); P.cube('arm_r',(-8,4,-3),(3,7,3),fur); P.cube('arm_r',(-8,2,-3),(3,2,3),lambda *a: PKN); P.cube('arm_r',(-8,1,-6),(3,1,3),lambda f,x,y,w,hh: None if f in('down','up') and x in(0,2) and y in(0,2) or f not in('up','down') and False else h('7a5520') if (x,y)==(1,1) else h('f3d27a'),.1)
    for s,n in((1,'leg_l'),(-1,'leg_r')): P.bone(n,'root',(3*s,2,0)); P.cube(n,(1 if s>0 else -5,0,-6),(4,2,8),lambda f,x,y,w,hh: PKN if f=='north' or (f=='up' and y<3) else C)
    P.bone('tail','body',(0,4,4),(-10,50,0)); P.cube('tail',(-1,2,3),(3,3,8),fur); P.cube('tail',(-2,2,9),(5,5,7),lambda f,x,y,w,hh: A3 if r.random()<.35 else A2)
    return P.finish()
