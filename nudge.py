# Finds surfaces that would flicker on Bedrock (parallel, overlapping, closer than .03) at rest and in many poses, and puffs up the smaller piece by a hair until none are left.
# Writes nudge.json, which export.py reads. Run: python3 export.py && python3 nudge.py && python3 export.py
import json,sys
from mat import mul,tr,rot,pt
STEP=.05; LIMIT=.035
def dot(a,b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
sub=lambda a,b:[a[0]-b[0],a[1]-b[1],a[2]-b[2]]
POSES=[(l,h) for l in(-35,-25,-12,0,12,25,35) for h in(-12,0,12)]
def clashes(bones,lev):
    out=set()
    for leg,hd in POSES:
        M={}; F=[]
        for b in bones:
            n=b['name']; p=[-b['pivot'][0],*b['pivot'][1:]]; r=b.get('rotation',[0,0,0]); r=[-r[0],-r[1],r[2]]
            r[0]+=leg if n in('leg_l','arm_r') else -leg if n in('leg_r','arm_l') else hd if n=='head' else 0
            M[n]=m=mul(M.get(b.get('parent'),tr(0,0,0)),mul(tr(*p),mul(rot(2,r[2]),mul(rot(1,r[1]),mul(rot(0,r[0]),tr(*[-q for q in p]))))))
            for ci,c in enumerate(b.get('cubes',[])):
                i=c.get('inflate',0)+lev.get((n,ci),0)*STEP; o,s=c['origin'],c['size']; x1,x2=-(o[0]+s[0])-i,-o[0]+i; y1,y2=o[1]-i,o[1]+s[1]+i; z1,z2=o[2]-i,o[2]+s[2]+i
                G=dict(north=((x2,y2,z1),(x1,y2,z1),(x2,y1,z1)),south=((x1,y2,z2),(x2,y2,z2),(x1,y1,z2)),east=((x2,y2,z2),(x2,y2,z1),(x2,y1,z2)),west=((x1,y2,z1),(x1,y2,z2),(x1,y1,z1)),up=((x1,y2,z1),(x2,y2,z1),(x1,y2,z2)),down=((x1,y1,z2),(x2,y1,z2),(x1,y1,z1)))
                for f in c['uv']:
                    a,u,v=[pt(m,q) for q in G[f]]; u,v=sub(u,a),sub(v,a); lu,lv=dot(u,u)**.5,dot(v,v)**.5
                    if lu<.01 or lv<.01: continue
                    u=[q/lu for q in u]; v=[q/lv for q in v]; F.append(((n,ci),a,u,v,lu,lv,[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]],s[0]*s[1]*s[2]))
        for i,A in enumerate(F):
            for B in F[:i]:
                if A[0]==B[0] or abs(dot(A[6],B[6]))<.9995 or abs(dot(sub(B[1],A[1]),A[6]))>=LIMIT: continue
                P=[sub([B[1][k]+B[2][k]*x*B[4]+B[3][k]*y*B[5] for k in range(3)],A[1]) for x in(0,1) for y in(0,1)]; us=[dot(q,A[2]) for q in P]; vs=[dot(q,A[3]) for q in P]
                if min(min(max(us),A[4])-max(min(us),0),min(max(vs),A[5])-max(min(vs),0))>.1: out.add((A[0],B[0]) if A[7]<=B[7] else (B[0],A[0]))
    return out
def fix(who):
    bones=json.load(open(f'raw/{who}.json')); lev={}
    for r in range(60):
        bad=clashes(bones,lev)
        if not bad: break
        done=set()
        for s,b in sorted(bad):
            if s in done or b in done: continue
            lev[s]=lev.get(s,0)+1; done|={s,b}
    print(who,'rounds',r,'left',len(bad),'most',max(lev.values(),default=0)*STEP,'pixels',flush=True)
    return who,{f'{n}#{c}':round(k*STEP,3) for (n,c),k in lev.items()}
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(5) as p: json.dump(dict(p.map(fix,['clerk','moss','barrel','gopher','packrat'])),open('nudge.json','w'),indent=1)
