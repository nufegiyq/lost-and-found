# The gremlin as a real game model: bones, whole-number cubes and one small painted texture.
# Front is -z, up is +y, 16 units = one block. All painting is done here in code.
import json,math,os,random,struct,zlib
def h(c): return tuple(int(c[i:i+2],16) for i in (0,2,4))
CLEAR=(0,0,0,0)
def shade(c,k): return tuple(max(0,min(255,int(q*k))) for q in c[:3])+(255,)
class Pony:
    def __init__(s,name,seed): s.name=name; s.B={}; s.r=random.Random(seed); s.S=128; s.px=[[CLEAR]*128 for _ in range(128)]; s.items=[]
    def bone(s,n,parent,pivot,rot=(0,0,0)): s.B[n]=dict(parent=parent,pivot=pivot,rot=rot,cubes=[])
    def cube(s,b,o,size,paint,inflate=0): c=dict(o=o,size=size,inflate=inflate,paint=paint,uv=None); s.B[b]['cubes'].append(c); s.items.append(c)
    def noise(s,c,v=.07): return shade(c,1+s.r.uniform(-v,v)) if len(c)==3 else c
    def faces(s,c):
        w,hh,d=c['size']; u,v=c['uv']
        return dict(east=(u,v+d,d,hh),north=(u+d,v+d,w,hh),west=(u+d+w,v+d,d,hh),south=(u+2*d+w,v+d,w,hh),up=(u+d,v,w,d),down=(u+d+w,v,w,d))
    def finish(s):
        x=y=row=0
        for c in sorted(s.items,key=lambda c:-(c['size'][1]+c['size'][2])):
            w,hh,d=c['size']; W,H=2*(w+d),d+hh
            if x+W>128: x=0; y+=row; row=0
            c['uv']=(x,y); x+=W; row=max(row,H); assert y+H<=128,(s.name,'texture is full')
        for c in s.items:
            for f,(u,v,w,hh) in s.faces(c).items():
                for j in range(hh):
                    for i in range(w):
                        q=c['paint'](f,i,j,w,hh); s.px[v+j][u+i]=CLEAR if q is None else s.noise(q)
        return s
def coat(r,a,b,p=.25): return lambda f,x,y,w,hh: b if r.random()<p else a
def parcel(col,dark,string,label=True): # brown paper, thin string off-centre, an address label with a stamp
    def p(f,x,y,w,hh):
        if f=='down': return dark
        if label and f in('east','west','north','south') and w>=5 and hh>=4 and w-4<=x<w-1 and 1<=y<3: return h('c4523f') if (x,y)==(w-2,1) else h('f4ecd8')
        if x==1 or (f=='up' and y==hh//2): return string
        if f!='up' and y==0: return dark
        return col
    return p
def crate(a,b,c): # a small wooden box: frame, planks, nails
    def p(f,x,y,w,hh):
        if f=='up': return b if y%2 else a
        if x in(0,w-1): return c
        return b if y%2 else a
    return p
INK=h('17110f'); WHT=(255,255,255); PINK=h('ef9d97')
def face(base,over=None,eye=(3,2,3),at=None):   # eye: width, first row, height; at: first column of each
    def p(f,x,y,w,hh):
        if f=='north':
            ew,ey,eh=eye
            for ex in at or (0,w-ew):
                if ex<=x<ex+ew and ey<=y<ey+eh: return (WHT if (x==ex and y==ey) else INK)
        q=over(f,x,y,w,hh) if over else None
        return q if q is not None else base(f,x,y,w,hh)
    return p
def muzzle(a,b,r):
    def p(f,x,y,w,hh):
        if f=='north':
            if y==1 and x in (1,w-2): return h('8a5a50')
            if y==hh-2 and abs(x-(w-1)/2)<=1: return h('8a5a50')
        return b if r.random()<.2 else a
    return p

def gremlin(pick=True):
    P=Pony('gremlin',7); r=P.r
    F1,F2,F3,F4=h('b0673c'),h('9b5731'),h('834727'),h('5a2f1d')          # bracken-red fur
    CR,CR2=h('d9c7b4'),h('c6b09d'); NO,NO2=h('d48f86'),h('bd7570'); IN=h('d09a86'); AM,AM2=h('f7d648'),h('e6b32f')
    SK,SK2,SK3=h('b1905f'),h('9c7c4f'),h('7f6340'); RO,RO2=h('d8c08a'),h('b89d68'); LE,LE2,LE3=h('4d5a66'),h('3f4a55'),h('2b333c'); BR,BR2=h('e2ba55'),h('b98a35')
    fur=lambda f,x,y,w,hh: F3 if r.random()<.13 else F2 if r.random()<.36 else F1
    def shag(edge,cols=(F1,F2,F3)):       # ragged painted fur; edge(face,x,w,h) says how far down each strand reaches
        def p(f,x,y,w,hh):
            if f=='down': return None
            if f!='up':
                e=edge(f,x,w,hh)
                if y>=e: return None
                if y>=e-1: return F4 if cols[2]==F3 else cols[2]
            return cols[(x*7+(y//3)*3+x//2)%3 if r.random()<.75 else r.randrange(3)]
        return p
    P.bone('root',None,(0,0,0)); P.bone('body','root',(0,4,0))
    def belly(f,x,y,w,hh):
        if f=='north' and 2<=x<w-2 and y<hh-1 and not (y==0 and x in(2,w-3)): return CR2 if r.random()<.25 else CR
        return fur(f,x,y,w,hh)
    P.cube('body',(-5,3,-4),(10,6,8),belly); P.cube('body',(-4,9,-3),(8,3,6),belly)
    k=random.Random(3); e1=[k.choice((2,3,3,4)) for _ in range(40)]
    P.cube('body',(-5,2,-4),(10,4,8),shag(lambda f,x,w,hh: 0 if f=='north' and 2<=x<w-2 else e1[x+(10 if f=='east' else 20 if f=='west' else 0)],(F2,F3,F3)),.3)
    # a strap with odd buttons, and the pocket watch that counts his day off
    def strap(f,x,y,w,hh):
        if f not in('north','south'): return None
        d=x-(hh-1-y)*1.1 if f=='north' else (w-1-x)-(hh-1-y)*1.1
        return LE if 0<=d<2 else None
    P.cube('body',(-5,3,-4),(10,9,8),strap,.25)
    P.bone('watch','body',(-2.5,8,-4.6))
    def watch(f,x,y,w,hh):
        if f!='north': return BR2
        if x in(0,4) and y in(0,4): return None
        if x in(0,4) or y in(0,4): return BR if (x+y)%3 else h('f3d27a')
        return h('3a2a1c') if (x,y) in((2,2),(2,1),(3,2)) else h('fff6dd')
    P.cube('watch',(-5,3,-6),(5,5,1),watch); P.cube('watch',(-3,8,-6),(1,1,1),lambda *a: BR2)
    # head: wide, low, nearly all nose and eyebrow
    P.bone('head','body',(0,12,-1))
    def fc(f,x,y,w,hh):
        if f=='north':
            for ex,pu in((1,2),(8,8)):
                if ex<=x<ex+3 and 3<=y<6:
                    if y==3: return F4                           # heavy lid
                    if x-ex==(1 if ex==1 else 1): return INK
                    return AM if y==4 else AM2
            if y==6 and (1<=x<4 or 8<=x<11): return F4           # bags under his eyes
            if y>=7: return CR2 if r.random()<.25 else CR
        return fur(f,x,y,w,hh)
    P.cube('head',(-6,11,-6),(12,9,9),fc)
    P.cube('head',(-4,11,-7),(8,3,1),lambda f,x,y,w,hh: h('5a3538') if f=='north' and ((y==1 and 1<=x<=6) or (y==2 and x in(0,7))) else CR2 if r.random()<.25 else CR)
    P.cube('head',(1,12,-8),(1,2,1),lambda *a: h('fbf3dc'))                                              # one lower tooth
    P.cube('head',(-2,13,-9),(4,3,3),lambda f,x,y,w,hh: h('7a4347') if f=='north' and y==2 and x in(0,3) else NO2 if (f=='down' or y==2 or r.random()<.2) else h('dc9d97') if f=='north' and (x,y)==(1,0) else NO)
    P.bone('brow_l','head',(3,18,-6),(0,0,15)); P.cube('brow_l',(0,17,-8),(6,2,2),lambda f,x,y,w,hh: F4 if (x+y)%3 else h('432215'))
    P.bone('brow_r','head',(-3,18,-6),(0,0,-9)); P.cube('brow_r',(-6,18,-8),(6,2,2),lambda f,x,y,w,hh: F4 if (x+y)%3 else h('432215'))
    k=random.Random(9); e2=[k.choice((5,6,7,8,9)) for _ in range(60)]
    P.cube('head',(-6,10,-6),(12,10,9),shag(lambda f,x,w,hh: (3 if x in(0,w-1) else 2 if x in(1,w-2) else 1) if f=='north' else e2[x+(12 if f=='east' else 24 if f=='west' else 0)]),.4)
    P.bone('tuft','head',(0,20,-1),(-14,0,6)); tf=[2,0,3,1,0]
    P.cube('tuft',(-2,20,-2),(5,5,3),lambda f,x,y,w,hh: None if f in('up','down') or y<tf[min(x,4)] else (F3,F4)[(x+y)%2])
    # long lop ears: one wears somebody's lost sock, the other carries a luggage tag
    def ear(f,x,y,w,hh): return IN if f=='north' and 0<y<hh-1 and 0<x<w-1 else F3 if r.random()<.3 else F2
    P.bone('ear_l','head',(6,18,-1),(0,-10,-32)); P.cube('ear_l',(5,16,-2),(9,4,2),ear)
    def sock(f,x,y,w,hh):
        t=(x if f in('north','down','up') else w-1-x) if f in('north','south','up','down') else 0
        t=(w-1-x) if f=='north' else x
        if f=='east': return h('d9584a')
        if f=='west': return h('efe3c8')
        return h('d9584a') if t>=w-2 else (h('3f8f8a') if t%2 else h('efe3c8'))
    P.cube('ear_l',(10,16,-2),(6,4,2),sock,.45)
    P.bone('ear_r','head',(-6,18,-1),(0,10,24)); P.cube('ear_r',(-14,16,-2),(9,4,2),ear)
    P.bone('tag','ear_r',(-12,16,-1),(0,0,-24)); P.cube('tag',(-13,14,-1),(1,2,1),lambda *a: RO)
    P.cube('tag',(-15,9,-1),(5,5,1),lambda f,x,y,w,hh: None if y==0 and x in(0,4) else h('c4523f') if y==1 and x==2 else h('8b7a5a') if f=='north' and y==3 and 0<x<4 else h('f1e6c8'))
    # arms are too long for him
    def arm(f,x,y,w,hh): return F4 if y==hh-1 else fur(f,x,y,w,hh)
    def hand(f,x,y,w,hh): return NO2 if f in('north','south','down') and x==1 and y>0 else NO
    for n,x,s in(('arm_l',5,1),('arm_r',-8,-1)):
        P.bone(n,'body',(x+1.5,11,0)); P.cube(n,(x,4,-1),(3,8,3),arm); P.cube(n,(x,2,-1),(3,2,3),hand,.15)
    # one boot, far too big, that belonged to somebody; the other foot is bare
    P.bone('leg_l','root',(2.5,4,0)); P.cube('leg_l',(1,1,-1),(3,3,3),fur); P.cube('leg_l',(0,0,-5),(5,2,7),lambda f,x,y,w,hh: LE3 if y==1 and f not in('up','down') or f=='down' else LE2 if f=='up' and y==0 else LE); P.cube('leg_l',(0,2,-2),(5,3,4),lambda f,x,y,w,hh: LE2 if y==0 or f=='up' else (BR if f=='north' and x==2 and y==1 else LE),.1)
    P.bone('leg_r','root',(-2.5,4,0)); P.cube('leg_r',(-4,1,-1),(3,3,3),fur); P.cube('leg_r',(-4,0,-4),(3,1,6),lambda f,x,y,w,hh: NO2 if (f=='up' and y==0 and x==1) or f=='down' else NO if (f=='up' and y<2) or f=='north' else F2)
    # the sack: patched, tied, and bigger than he is
    P.bone('sack','body',(0,12,4),(12,0,-5))
    patch={}
    def sk(f,x,y,w,hh):
        if f=='south' and 7<=x<11 and 3<=y<7: return h('4f8a86') if not (x in(7,10) and y in(3,6)) else RO
        if f=='east' and 2<=x<6 and 4<=y<8: return h('c9713f') if (x+y)%3 else RO
        if f=='west' and 4<=x<8 and 2<=y<6: return h('5f8a48') if (x*y)%4 else RO
        if f=='down' or y==hh-1: return SK3
        return SK2 if (x+y*2)%5==0 or r.random()<.22 else SK
    P.cube('sack',(-7,2,4),(14,12,10),sk); P.cube('sack',(-6,14,5),(12,3,8),lambda f,x,y,w,hh: SK3 if (x%4==0 and f!='up') else SK2 if r.random()<.3 else SK)
    P.cube('sack',(-6,3,14),(12,9,1),lambda f,x,y,w,hh: h('4f8a86') if f=='south' and 4<=x<9 and 2<=y<7 and not (x in(4,8) and y in(2,6)) else RO if f=='south' and 4<=x<9 and 2<=y<7 else SK2 if r.random()<.25 else SK)
    P.cube('sack',(-4,17,6),(8,2,6),lambda f,x,y,w,hh: RO if y==0 and f!='up' else RO2 if f!='up' else SK3)
    P.cube('sack',(-5,19,5),(10,2,8),lambda f,x,y,w,hh: SK3 if f=='up' and 0<x<w-1 and 0<y<hh-1 else SK2 if x%3==0 else SK)
    # somebody's things: sword, pickaxe, fishing-rod end, book
    ST,ST2=h('8a6238'),h('6b4a28'); DI,DI2=h('5fd6cf'),h('3aa9a8'); IRN,IRN2=h('d4d8dc'),h('9ba2aa')
    P.bone('sword','sack',(3,20,9),(10,0,-22)); P.cube('sword',(3,18,9),(1,8,1),lambda f,x,y,w,hh: ST if y%2 else ST2); P.cube('sword',(1,20,9),(5,1,1),lambda *a: DI2,.15); P.cube('sword',(3,26,9),(1,1,1),lambda *a: DI,.3)
    P.bone('axe','sack',(-3,20,9),(-6,20,20)); P.cube('axe',(-3,17,9),(1,12,1),lambda f,x,y,w,hh: ST if y%3 else ST2); P.cube('axe',(-6,27,9),(7,2,1),lambda f,x,y,w,hh: IRN if (x+y)%3 else IRN2,.12); P.cube('axe',(-7,25,9),(2,2,1),lambda *a: IRN2,.1); P.cube('axe',(0,25,9),(2,2,1),lambda *a: IRN2,.1)
    P.bone('book','sack',(0,20,7),(-16,0,8)); P.cube('book',(-1,19,6),(4,5,2),lambda f,x,y,w,hh: h('f4ecd8') if f=='up' or (f in('east','west') and x==1) else BR if y==1 and f in('north','south') else h('9a3f4a'))
    # his tip: one carrot, tucked behind his ear like a pencil
    P.bone('tip','head',(-5,20,-3),(0,0,62)); P.cube('tip',(-6,17,-5),(2,5,2),lambda f,x,y,w,hh: h('d97420') if (x+y)%3==0 else h('ee8b2f')); P.cube('tip',(-6,22,-4),(2,3,1),lambda f,x,y,w,hh: (h('6ea23f') if (x+y)%2 else h('568531')) if y or x else None)
    return P.finish()
def pickaxe():       # what he hands back in the picture
    P=Pony('pickaxe',4); D,D2,D3=h('74e3da'),h('45bdb8'),h('2c8f90'); S1,S2=h('8a6238'),h('6b4a28')
    P.bone('root',None,(0,0,0)); P.cube('root',(0,-9,0),(1,16,1),lambda f,x,y,w,hh: S1 if y%3 else S2,.1)
    P.cube('root',(-3,7,0),(7,2,1),lambda f,x,y,w,hh: D if (x+y)%3 else D2,.2); P.cube('root',(-5,5,0),(2,3,1),lambda f,x,y,w,hh: D2 if y else D,.18); P.cube('root',(4,5,0),(2,3,1),lambda f,x,y,w,hh: D2 if y else D,.18)
    P.cube('root',(-6,3,0),(1,2,1),lambda *a: D3,.15); P.cube('root',(6,3,0),(1,2,1),lambda *a: D3,.15)
    return P.finish()
