"""Editable 20 s mechanical watch study. Run with blender -b --factory-startup -P watch_scene.py -- NEW.blend."""
from pathlib import Path
from math import sin, cos, pi
import sys
import bpy
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
dst=Path(args[0]).resolve()
if dst.suffix.lower()!='.blend' or dst.exists() or not bpy.app.background:
    raise RuntimeError('Run in a new background process and choose an unused .blend')
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.name='ORIEL • calibre 01 | concept'
s['note']='Original design study. Layout and movement are conceptual.'
def group(name):
    c=bpy.data.collections.new(name);s.collection.children.link(c)
    return c
model=group('CODEX_Model'); stage=group('CODEX_Stage')
def obj(n,data=None,pa=None,loc=(0,0,0),rot=(0,0,0)):
    a=bpy.data.objects.new(n,data)
    (stage if a.type in ('CAMERA','LIGHT') else model).objects.link(a)
    a.parent=pa;a.location=loc;a.rotation_euler=rot
    return a
def mat(n,c,rough=.27,metal=0,em=0):
    m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
    node=next(p for p in m.node_tree.nodes if p.type=='BSDF_PRINCIPLED')
    for k,v in [('Base Color',(*c,1)),('Metallic',metal),('Roughness',rough),('Emission Color',(*c,1)),('Emission Strength',em)]:
        node.inputs[k].default_value=v
    return m
gold=mat('Warm polished edges',(.84,.51,.20),.205,.92)
satin=mat('Champagne satin',(.78,.51,.29),.32,.88)
case=mat('Titanium',(.29,.36,.42),.23,.94)
ink=mat('Keram black',(.009,.016,.018),.24,.36)
enamel=mat('Lagoon enamel',(.006,.064,.070),.32,.54)
track=mat('Brushed chapter ring',(.012,.088,.084),.39,.55)
lume=mat('Luminous ceramic',(.98,.87,.61),.3,.15,.22)
ruby=mat('Carmine',(.63,.026,.008),.2,.43,.16)
band=mat('Calfskin',(.009,.016,.016),.49,.04)
steel=mat('Brushed steel',(.5,.59,.62),.30,.94)
def mesh(n,vs,fs,m,pa,loc,bevel=0,rot=(0,0,0)):
    d=bpy.data.meshes.new(n);d.from_pydata(vs,[],fs);d.update()
    o=obj(n,d,pa,loc,rot);d.materials.append(m)
    if bevel:
        b=o.modifiers.new('Edge highlights','BEVEL');b.width=bevel;b.segments=3
        o.modifiers.new('Facets','WEIGHTED_NORMAL')
    return o
def ring(n,r0,r,z,h,m,pa,b=.006,x=0,y=0,N=128,teeth=0):
    V=[];F=[]
    if teeth:N=teeth*4
    for i in range(N):
        a=2*pi*i/N
        outer=r-(.046 if teeth and i%4 in (0,3) else 0)
        for R,d in [(max(.0001,r0),-h/2),(outer,-h/2),(outer,h/2),(max(.0001,r0),h/2)]:
            V.append((cos(a)*R,sin(a)*R,d))
        for j in range(4):
            k=4*i;t=4*((i+1)%N)
            F.append((k+j,t+j,t+(j+1)%4,k+(j+1)%4))
    return mesh(n,V,F,m,pa,(x,y,z),b)
def box(n,x,y,z,w,l,h,m,pa,rz=0,b=.008):
    return mesh(n,[(i*w/2,j*l/2,k*h/2) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],
        [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,pa,(x,y,z),b,(0,0,rz))
def bars(n,R,z,w,l,h,m,pa,N,accept=lambda i:True,x=0,y=0):
    V=[];F=[]
    for i in range(N):
        if not accept(i):continue
        a=i*2*pi/N; p=len(V)
        for k in [-1,1]:
            for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]:
                V.append((cos(a)*i*w/2-sin(a)*(R+j*l/2),sin(a)*i*w/2+cos(a)*(R+j*l/2),k*h/2))
        for face in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:F.append(tuple(p+k for k in face))
    return mesh(n,V,F,m,pa,(x,y,z),min(.006,w/5,h/4))
def text(t,x,y,z,size,m,pa,space=1.0):
    d=bpy.data.curves.new(t,'FONT');d.body=t;d.align_x='CENTER';d.align_y='CENTER';d.extrude=.002;d.size=size;d.space_character=space
    d.materials.append(m)
    return obj(t,d,pa,(x,y,z))
root=obj('000 | Movement')
back=obj('010 | Housing',pa=root);plate=obj('020 | Plate',pa=root)
train=obj('030 | Wheel train',pa=root);dial=obj('040 | Dial',pa=root)
hands=obj('050 | Hands',pa=root);bezel=obj('060 | Bezel',pa=root)
ring('Body',1.76,2.07,-.03,.62,case,back,.09)
ring('Back',0,1.97,-.38,.13,case,back,.04)
ring('Lower reveal',1.88,2.03,-.31,.055,gold,back,.012)
ring('Band',2.051,2.08,-.05,.115,satin,back,.01)
for sign in (-1,1):
    for side in (-1,1):
        box('Lug',side*1.02,sign*1.94,-.06,.29,.87,.42,case,back,.105*side*sign,.09)
    box('Leather',0,sign*3.40,-.10,1.73,2.55,.22,band,back,0,.096)
    for side in (-1,1):
        for k in range(21):box('Stitch',side*.729,sign*(2.31+k*.11),.012,.016,.068,.012,satin,back,0,.003)
    for k in range(5):box('Channel',0,sign*(2.43+.113*k),.011,1.23,.015,.01,ink,back,0,.003)
crown=obj('Crown shaft',pa=back,loc=(2.09,0,-.025),rot=(0,pi/2,0))
ring('Crown',0,.239,.145,.26,satin,crown,.012,teeth=32)
ring('Crown tip',0,.193,.274,.054,case,crown,.024)
ring('Cabochon',0,.139,.306,.035,enamel,crown,.015)
ring('Movement bed',0,1.726,-.215,.15,ink,plate,.04)
for r in (1.10,1.38,1.55,1.64):ring('Engine turn',r,r+.014,-.136,.008,satin,plate,.002)
wheels=[]
for j,(x,y,r,teeth) in enumerate([(-.64,.34,.77,42),(.60,.65,.513,28),(.63,-.54,.69,38),(-.52,-.86,.437,24),(-1.28,-.49,.265,16)]):
    a=obj('Wheel %02d'%j,pa=train,loc=(x,y,0));wheels.append((a,teeth))
    ring('Teeth',r*.70,r,.015,.085,satin if j%2 else gold,a,.008,teeth=teeth)
    ring('Lip',r*.70,r*.74,.063,.019,steel,a,.004)
    bars('Spokes',r*.425,.011,.066,r*.63,.078,satin,a,6)
    ring('Hub',0,r*.215,.01,.11,gold,a,.014,N=48)
    ring('Pinion',0,.066,.015,.27,steel,a,.009,N=40)
    ring('Bearing',0,.048,.158,.026,ruby,a,.008,N=40)
for i in range(10):
    a=i*pi/5+.1
    o=ring('Screw',0,.057,-.09,.08,steel,plate,.008,1.62*cos(a),1.62*sin(a),32)
    box('Slot',0,0,.04,.085,.013,.004,ink,o,a,.001)
ring('Dial',0,1.772,.227,.106,enamel,dial,.022,N=192)
ring('Chapter ring',1.477,1.771,.286,.02,track,dial,.004)
for r in [1.464,1.496,1.678]:ring('Rail',r,r+.01,.302,.012,gold,dial,.003)
bars('Minute ticks',1.593,.305,.013,.088,.015,lume,dial,60,lambda i:i%5!=0)
bars('Quarter ticks',1.59,.305,.027,.135,.017,gold,dial,12)
bars('Hours',1.276,.32,.094,.266,.064,gold,dial,12,lambda i:i not in (0,3,9))
bars('Inlay',1.28,.353,.041,.19,.009,lume,dial,12,lambda i:i not in (0,3,9))
for i,t in [(0,'12'),(3,'9'),(9,'3')]:
    text(t,-1.284*sin(i*pi/6),1.284*cos(i*pi/6),.31,.30,lume,dial)
for i in range(12):
    r=.92+i*.016
    ring('Turned face',r,r+.003,.282,.005,track,dial,0,N=144)
text('O R I E L',0,.723,.294,.184,lume,dial)
text('M E C A N I Q U E',0,.553,.295,.060,gold,dial)
ring('Small seconds',0,.40,.293,.025,ink,dial,.01,0,-.686)
ring('Small seconds rim',.392,.412,.303,.026,gold,dial,.006,0,-.686)
bars('Subticks',.335,.31,.01,.049,.012,lume,dial,40,x=0,y=-.686)
small=obj('Running seconds',pa=dial,loc=(0,-.686,.327))
box('Small seconds hand',0,.106,0,.022,.415,.015,ruby,small)
ring('Pivot',0,.042,.015,.03,gold,small,.007,N=40)
for j,(ang,l,w) in enumerate([(1.00,1.04,.10),(-1.03,1.435,.066)]):
    arm=obj('Hours' if j==0 else 'Minutes',pa=hands,rot=(0,0,ang),loc=(0,0,.398+j*.049))
    box('Dauphine',0,l*.45,0,w,l,.038,gold,arm,0,.018)
    box('Lume',0,l*.52,.020,w*.44,l*.725,.009,lume,arm,0,.003)
ring('Canon',0,.102,.426,.155,gold,hands,.02)
ring('Jewel',0,.064,.507,.044,ink,hands,.012)
ring('Rehaut',1.72,2.044,.387,.266,satin,bezel,.047,N=192)
ring('Ceramic bezel',1.79,1.983,.516,.047,ink,bezel,.014,N=192)
ring('Polished lip',1.717,1.763,.505,.086,gold,bezel,.021,N=192)
bars('Bezel cuts',1.889,.544,.012,.073,.011,satin,bezel,120,lambda i:i%10!=0)
bars('Cardinals',1.889,.545,.028,.119,.016,lume,bezel,12)
# Real area lights, reflected in the machined parts.
def light(n,loc,col,power,sx,sy,target=(0,0,0)):
    l=bpy.data.lights.new(n,'AREA');o=obj(n,l,loc=loc)
    l.shape='RECTANGLE';l.energy=power;l.size=sx;l.size_y=sy;l.color=col
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o
light('Silk key',(-4,4,6),(1,.87,.69),806,4,5)
light('Strip',(5,0,3),(.60,.85,1),560,1.15,6)
light('Gold edge',(1,5,-2),(1,.62,.33),700,5,1)
light('Strip left',(-5,-2,0),(.53,.81,1),420,1,6)
light('Fill',(0,-4,6),(1,.97,.89),245,6,1)
s.world=bpy.data.worlds.new('Gallery');s.world.color=(.09,.126,.15)
cam=obj('Camera',bpy.data.cameras.new('Macro'))
s.camera=cam;cam.data.clip_start=.019;cam.data.clip_end=160
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.render.engine='CYCLES';s.cycles.samples=6;s.cycles.max_bounces=3;s.cycles.use_denoising=True
s.cycles.use_adaptive_sampling=False;s.render.use_persistent_data=True
s.render.fps=24;s.frame_start=1;s.frame_end=480
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.image_settings.compression=12
s.render.film_transparent=True;s.render.filepath='//frames/O_';s.render.use_overwrite=False
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
for sec,title in [(0,'Face'),(4,'Orbit'),(7,'Assembly'),(11,'Escapement'),(14,'Return'),(17,'Signature')]:
    s.timeline_markers.new(title,frame=1+24*sec)
def ease(x):
    x=min(1,max(x,0));return x*x*(3-2*x)
def key(o,prop,v):
    setattr(o,prop,v);o.keyframe_insert(data_path=prop,frame=frame)
for frame in range(1,481):
    t=(frame-1)/24
    for j,(part,h) in enumerate([(back,-2.40),(plate,-1.55),(train,-.48),(dial,.88),(hands,1.59),(bezel,2.35)]):
        spread=ease((t-7-.11*abs(j-2.5))/2.92)*(1-ease((t-14-.085*(5-j))/2.29))
        key(part,'location',(0,0,spread*h))
    for j,(wheel,n) in enumerate(wheels):key(wheel,'rotation_euler',(0,0,(-1)**j*24/n*.86*t))
    key(small,'rotation_euler',(0,0,-t*pi/30-.8))
    if t<4:
        u=t/4; eye=(2.2-2.5*u,-3.4+u,3.6+1.27*u);target=(-.43+.74*u,.86-.75*u,.30);lens=76-14*u;roll=-.21+.24*u
    elif t<7:
        u=(t-4)/3;eye=(5.7-3.2*u,-3.7,9.4+2*u);target=(0,0,0);lens=43-3*u;roll=-.44+.32*u
    elif t<11:
        u=(t-7)/4;eye=(10+3*u,-6+4*u,7-4*u);target=(0,0,0);lens=37-6*ease(u);roll=-.55
    elif t<14:
        u=ease((t-11)/3);eye=(3.35-4.5*u,-2.85+1.57*u,.86-.30*u);target=(-.56+.58*u,.32-.69*u,-.47);lens=34+4*u;roll=.12-.34*u
    elif t<17:
        u=ease((t-14)/3);eye=(11-5*u,-4,4+6*u);target=(0,0,0);lens=27+13*u;roll=-.49+.66*u
    else:
        u=ease((t-17)/2.6);eye=(2.8-1.2*u,-4.8,11.1);target=(0,0,.0);lens=43+2*u;roll=-.16

    direction=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y')
    from mathutils import Quaternion
    pose=direction@Quaternion((0,0,1),roll)
    key(cam,'location',Vector(eye)+(pose@Vector((-2.22,0,0)) if t>=17 else Vector((0,0,0))))
    key(cam,'rotation_euler',pose.to_euler())
    key(cam.data,'lens',lens)
s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
print('ORIEL',len(s.objects),s.camera.name,s.frame_end)
