# Turns the five models into the two packs (Java and Bedrock) and the bone list the plugin moves on Java.
# The models are right-handed with the front at -z. Java item models use the same axes. Bedrock mirrors x.
import json,os,re,shutil,struct,zipfile,zlib
from model import gremlin
from options import moss,barrel
from rodents import gopher,packrat
VERSION=[0,2,0]; NS='lostfound'; SC=.9375; P=[gremlin(),moss(),barrel(),gopher(),packrat()]; P[0].name='clerk'
def png(px,path):
    raw=b''.join(b'\0'+b''.join(bytes(p) for p in r) for r in px); ch=lambda t,d: struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    open(path,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',len(px[0]),len(px),8,6,0,0,0))+ch(b'IDAT',zlib.compress(raw,9))+ch(b'IEND',b''))
NUDGE=json.load(open('nudge.json')) if os.path.exists('nudge.json') else {}       # hair-thin puffs that keep surfaces apart, see nudge.py
def w(p,o): os.makedirs(os.path.dirname(p),exist_ok=True); json.dump(o,open(p,'w'),indent=1)
for d in('jpack','bpack'): shutil.rmtree(d,ignore_errors=True)
n4=lambda q: round(q,4); rig=[]
w('jpack/pack.mcmeta',{"pack":{"description":"The Lost and Found: five gremlins","min_format":97,"max_format":97}})
for m in P:
    os.makedirs(f'jpack/assets/{NS}/textures/item',exist_ok=True); png(m.px,f'jpack/assets/{NS}/textures/item/{m.name}.png'); os.makedirs('bpack/textures/entity',exist_ok=True); png(m.px,f'bpack/textures/entity/{m.name}.png')
    bones=[]; raws=[]
    for n,b in m.B.items():
        pv,rt=b['pivot'],b['rot']; rig.append(' '.join(map(str,[m.name,n,b['parent'] or '-',*map(n4,pv),*rt,1 if b['cubes'] else 0]))); els=[]; cubes=[]; rawc=[]
        for ci,c in enumerate(b['cubes']):
            o,s=c['o'],c['size']
            f={k:(u,v,u+a,v+h_) for k,(u,v,a,h_) in m.faces(c).items()}; u1,v1,u2,v2=f['down']; f['down']=(u1,v2,u2,v1); i=c['inflate']+NUDGE.get(m.name,{}).get(f'{n}#{ci}',0)
            fr=[n4(8+o[k]-pv[k]-i) for k in range(3)]; to=[n4(8+o[k]-pv[k]+s[k]+i) for k in range(3)]; assert all(-16<=q<=32 for q in fr+to),(m.name,n,fr,to)
            blank=lambda k:(lambda x,y,ww,hh: all(m.px[y+j][x+i_][3]==0 for j in range(hh) for i_ in range(ww)))(*m.faces(c)[k])
            els.append({"from":fr,"to":to,"faces":{k:{"uv":[q/8 for q in a],"texture":"#coat"} for k,a in f.items() if not blank(k)}}); uv={}
            for k,(a1,b1,a2,b2) in f.items():
                if not blank(k): uv[k]={"uv":[a2,b2],"uv_size":[a1-a2,b1-b2]} if k in('up','down') else {"uv":[a1,b1],"uv_size":[a2-a1,b2-b1]}
            q={"origin":[n4(-(o[0]+s[0])),n4(o[1]),n4(o[2])],"size":[n4(k) for k in s],"uv":uv}
            if i: q["inflate"]=n4(i)
            cubes.append(q); raw_=dict(q); raw_['inflate']=c['inflate']; rawc.append(raw_)
        if els:
            w(f'jpack/assets/{NS}/models/item/{m.name}_{n}.json',{"textures":{"coat":f"{NS}:item/{m.name}","particle":f"{NS}:item/{m.name}"},"elements":els}); w(f'jpack/assets/{NS}/items/{m.name}_{n}.json',{"model":{"type":"minecraft:model","model":f"{NS}:item/{m.name}_{n}"}})
        g={"name":n,"pivot":[-pv[0] if pv[0] else 0,pv[1],pv[2]]}
        if b['parent']: g["parent"]=b['parent']
        if any(rt): g["rotation"]=[-rt[0],-rt[1],rt[2]]
        if cubes: g["cubes"]=cubes
        bones.append(g); r_=dict(g); r_['cubes']=rawc; raws.append(r_)
    w(f'bpack/models/entity/{m.name}.geo.json',{"format_version":"1.12.0","minecraft:geometry":[{"description":{"identifier":f"geometry.{NS}.{m.name}","texture_width":128,"texture_height":128,"visible_bounds_width":4,"visible_bounds_height":4,"visible_bounds_offset":[0,1.2,0]},"bones":bones}]})
    w(f'raw/{m.name}.json',raws)
    w(f'bpack/entity/{m.name}.entity.json',{"format_version":"1.10.0","minecraft:client_entity":{"description":{"identifier":f"{NS}:{m.name}","materials":{"default":"entity_alphatest"},"textures":{"default":f"textures/entity/{m.name}"},"geometry":{"default":f"geometry.{NS}.{m.name}"},
      "scripts":{"scale":str(SC),"animate":["idle","look",{"walk":"query.modified_move_speed > 0.01"}]},"animations":{"idle":f"animation.{NS}.{m.name}.idle","look":f"animation.{NS}.look","walk":f"animation.{NS}.{m.name}.walk"},"render_controllers":[f"controller.render.{NS}"]}}})
    # The same movements as Rig.java. Bedrock's x and y rotations run the other way round, its z the same.
    t="query.life_time"; sp="math.min(query.modified_move_speed * 6.0, 1.0)"; S=lambda ph,a: f"math.sin(query.modified_distance_moved * 400 + {ph}) * {a} * {sp}"; has=lambda *q: [k for k in q if k in m.B]
    idle={"body":{"position":[0,f"math.sin({t}*100)*0.1",0]}}; walk={"body":{"position":[0,f"math.abs(math.sin(query.modified_distance_moved * 400)) * 0.5 * {sp}",0],"rotation":[0,0,S(0,5)]}}
    for k,a,b_ in(("ear_l",47,0),("ear_r",61,50)):
        if k in m.B: idle[k]={"rotation":[0,0,f"math.sin({t}*{a}+{b_}) > 0.95 ? math.sin({t}*1100)*8 : 0"]}
    for k in has("ch_l","ch_r"): idle[k]={"rotation":[f"math.sin({t}*500)*2.5",0,0]}
    for k in has("tail"): idle[k]={"rotation":[0,f"math.sin({t}*110)*10",0]}
    for k in has("tag","lan"): idle[k]={"rotation":[f"math.sin({t}*90)*4",0,0]}; walk[k]={"rotation":[S(130,14),0,0]}
    for k in has("sack","pack"): walk[k]={"rotation":[0,0,S(40,3)]}
    for k in has("lid"): idle[k]={"rotation":[f"math.sin({t}*70)*1.5",0,0]}; walk[k]={"rotation":[f"math.abs(math.sin(query.modified_distance_moved * 400)) * -5 * {sp}",0,0]}
    for k,ph in(("leg_l",0),("leg_r",180)): walk[k]={"rotation":[S(90+ph,24),0,0],"position":[0,f"math.max(0, math.sin(query.modified_distance_moved * 400 + {ph})) * 1.2 * {sp}",0]}
    walk["arm_l"]={"rotation":[S(270,12),0,0]}; walk["arm_r"]={"rotation":[S(90,2.4 if m.name=='packrat' else 12),0,0]}
    A={f"animation.{NS}.{m.name}.idle":{"loop":True,"bones":idle},f"animation.{NS}.{m.name}.walk":{"loop":True,"bones":walk}}
    if m is P[0]: A[f"animation.{NS}.look"]={"loop":True,"bones":{"head":{"rotation":["query.target_x_rotation","query.target_y_rotation",0]}}}
    w(f'bpack/animations/{m.name}.json',{"format_version":"1.8.0","animations":A}); print(m.name,sum(1 for b in m.B.values() if b['cubes']),'moving parts, bones:',' '.join(m.B))
w('bpack/render_controllers/lostfound.json',{"format_version":"1.8.0","render_controllers":{f"controller.render.{NS}":{"geometry":"Geometry.default","materials":[{"*":"Material.default"}],"textures":["Texture.default"]}}})
w('bpack/manifest.json',{"format_version":2,"header":{"name":"The Lost and Found","description":"Five gremlins who bring your things back","uuid":"6d2f8a14-93be-4c71-8e05-b1c7d4e96f32","version":VERSION,"min_engine_version":[1,21,0]},"modules":[{"type":"resources","uuid":"f81b3c57-0a6d-4d92-a4e8-29d5c60b7e41","version":VERSION}]})
w('bpack/textures/textures_list.json',[f"textures/entity/{m.name}" for m in P]); shutil.copy(f'jpack/assets/{NS}/textures/item/clerk.png','jpack/pack.png'); shutil.copy('jpack/pack.png','bpack/pack_icon.png'); open('rig.txt','w').write('\n'.join(rig)+'\n')
def pack(d,out): # fixed dates, so the same model always gives the same file
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
        for r,ds,fs in os.walk(d):
            ds.sort()
            for f in sorted(fs): i=zipfile.ZipInfo(os.path.relpath(os.path.join(r,f),d),(2026,1,1,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; z.writestr(i,open(os.path.join(r,f),'rb').read())
pack('jpack','lostfound-java.zip'); pack('bpack','lostfound.mcpack'); print('java',os.path.getsize('lostfound-java.zip'),'bedrock',os.path.getsize('lostfound.mcpack'))
