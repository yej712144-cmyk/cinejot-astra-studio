"""An invented coastal stop. In Blender, run this in a fresh background session with -- new.blend."""
import sys,random,bpy
from pathlib import Path
from math import sin,cos,pi,atan2,hypot
from mathutils import Vector
dst=Path(sys.argv[sys.argv.index('--')+1]).absolute()
if dst.exists() or not bpy.app.background or dst.suffix!='.blend':raise ValueError('Please specify a new .blend in background mode')
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.name='Bay 07   /   Afternoon express'
def collection(n):
    c=bpy.data.collections.new(n);s.collection.children.link(c);return c
C=collection('01   Sea & harbour')
rng=random.Random(36)
def material(n,c,rough=.48,metal=0,e=0):
    m=bpy.data.materials.new(n)
    m.use_nodes=True
    node=m.node_tree.nodes.get('Principled BSDF')
    rgba=(*c,1);m.diffuse_color=rgba
    for k,v in [('Base Color',rgba),('Roughness',rough),('Metallic',metal),('Emission Color',rgba),('Emission Strength',e)]:
        node.inputs[k].default_value=v
    return m
ocean=material('Lagoon',(.023,.38,.44),.19,.28)
cream=material('Enamel',(.95,.845,.612),.34)
chalk=material('White pine',(.98,.948,.78),.46)
clay=material('Cinnabar',(.91,.093,.025),.28,.09)
teal=material('Verdigris',(.033,.235,.226),.34,.24)
rib=material('Roof seam',(.076,.32,.30),.34,.20)
ink=material('Iron',(.016,.04,.047),.33,.32)
brass=material('Signal brass',(.91,.44,.035),.33,.18)
window=material('Reflective blue',(.041,.14,.18),.182,.39)
panel=material('Mint siding',(.49,.74,.64))
wood=material('Cedar',(.43,.218,.094))
peach=material('Deck',(.75,.54,.34))
gray=material('Sea wall',(.48,.525,.48))
stone=material('Basalt',(.13,.20,.20))
moss=material('Pine',(.046,.29,.148))
leaf=material('Young leaves',(.27,.54,.125))
foam=material('Sea shimmer',(.38,.81,.76),.21,.35)
lamp=material('Lantern',(1,.61,.18),.24,0,2)
glass=material('Sunlit glass',(.96,.525,.19),.29,.0,.6)
def obj(n,d,p=None,loc=(0,0,0),rot=(0,0,0)):
    a=bpy.data.objects.new(n,d);C.objects.link(a)
    a.parent=p;a.location=loc;a.rotation_euler=rot;return a
def mesh(name,vertices,faces,m,p=None,loc=(0,0,0),rot=(0,0,0),b=0):
    d=bpy.data.meshes.new(name);d.from_pydata(vertices,[],faces);d.update()
    d.materials.append(m)
    a=obj(name,d,p,loc,rot)
    if b:
        mod=a.modifiers.new('Rolled edge','BEVEL');mod.width=b;mod.segments=3
        mod=a.modifiers.new('Face normals','WEIGHTED_NORMAL')
    return a
def box(loc,dim,m,b=0,p=None,r=(0,0,0),n='Block'):
    x,y,z=[i/2 for i in dim]
    v=[(i*x,j*y,k*z) for k in [-1,1] for j in [-1,1] for i in [-1,1]]
    return mesh(n,v,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],m,p,loc,r,b)
def rod(a,b,rad,m,p=None,n=12):
    a,b=Vector(a),Vector(b);l=(b-a).length
    v=[(rad*cos(i*pi*2/n),rad*sin(i*pi*2/n),z) for z in [-l/2,l/2] for i in range(n)]
    f=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))]
    return mesh('Rod',v,f,m,p,(a+b)*.5,(b-a).to_track_quat('Z','Y').to_euler())
def word(st,loc,v,m,p=None,angle=0):
    f=bpy.data.curves.new('Lettering','FONT');f.body=st;f.size=v;f.align_x='CENTER';f.align_y='CENTER'
    f.materials.append(m);f.extrude=.006
    return obj(st,f,p,loc,(pi/2,0,angle))
def rock(x,y,z,r,m):
    n=7;v=[];scale=rng.uniform(.56,1.04)
    for j,R in enumerate([.7,1,.63]):
        for i in range(n):
            a=i*pi*2/n+.12*j;k=R*rng.uniform(.8,1.14)
            v.append((k*r*cos(a),scale*k*r*sin(a),r*((j-1)*.72+rng.uniform(-.16,.16))))
    fs=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(2) for i in range(n)]
    fs+=[tuple(range(14,21)),tuple(reversed(range(7)))]
    return mesh('Facet',v,fs,m,loc=(x,y,z))
# A real tessellated water surface and a fine ripple normal field.
N=178
def wave(x,y):return .034*sin(x*1.4+y*1.7)+.046*sin(.6*x+2.65*y)+.023*sin(5.2*y+.21*x)
v=[]
for j in range(N):
    for i in range(N):
        x,y=(i-N//2)*.26,(j-N//2)*.26
        v.append((x,y,wave(x,y)))
sea=mesh('Sea',v,[(q,q+1,q+1+N,q+N) for j in range(N-1) for i in range(N-1) for q in [j*N+i]],ocean)
for p in sea.data.polygons:p.use_smooth=True
tree=ocean.node_tree
tex=tree.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=95;tex.inputs['Detail'].default_value=2
bump=tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.16;bump.inputs['Distance'].default_value=.046
tree.links.new(tex.outputs['Fac'],bump.inputs['Height']);tree.links.new(bump.outputs[0],tree.nodes.get('Principled BSDF').inputs['Normal'])
box((0,0,-.14),(500,500,.08),ocean)
for i in range(146):
    x=rng.uniform(-20,20);y=rng.uniform(-14,17)
    box((x,y,wave(x,y)+.021),(rng.uniform(.23,1.25),.043,.018),foam,.006)
for i in range(50):
    x=rng.choice([-1,1])*rng.uniform(6.5,10.8);y=rng.uniform(-1.5,5.3)
    rock(x,y,.1,rng.uniform(.27,1),rng.choice([stone,gray,stone]))
for x,y,q in [(7,8,1.0),(-10,6,.75),(-5,12,.57)]:
    boat=obj('Dinghy',None,loc=(x,y,.08),rot=(0,0,rng.uniform(-.5,.5)));boat.scale=(q,)*3
    box((0,0,.14),(1.81,.62,.3),chalk,.136,boat)
    box((0,0,.288),(1.5,.51,.09),wood,.04,boat)
    rod((0,0,.2),(0,0,2.36),.022,ink,boat)
    mesh('Sail',[(-.05,0,2.28),(-.96,.05,.49),(-.05,0,.49)],[(0,1,2)],cream,boat)
    mesh('Jib',[(.08,0,2),(.88,.08,.49),(.08,0,.49)],[(0,1,2)],clay,boat)
    for f in (1,61,121,181,240):
        boat.location.z=.115+.046*sin(f*.05+x)
        boat.rotation_euler.x=.045*sin(f*.08+y);boat.keyframe_insert(data_path='location',frame=f);boat.keyframe_insert(data_path='rotation_euler',frame=f)
C=collection('02   Viaduct')
for x in range(-36,37,3):
    for y in (-3.33,-1.68):
        rod((x,y,-.75),(x,y,1.39),.24,gray,n=10)
        rod((x,y,.81),(x,y,.94),.255,cream,n=10)
    box((x,-2.5,1.19),(.8,2.78,.31),gray,.04)
for y in (-3.45,-1.55):
    box((0,y,1.455),(72,.23,.48),stone)
    box((0,y,1.68),(72,.24,.1),gray)
for i in range(-76,77):box((i*.45,-2.5,1.75),(.205,2.17,.13),wood,.016)
for y in (-3.05,-1.95):box((0,y,1.87),(69,.11,.12),ink,.018)
for x in range(-6,7,2):
    for y in (-.67,3.62):
        box((x,y,.87),(.6,.6,2.42),gray,.04)
box((0,1.5,1.83),(14,5.68,.67),gray,.075)
box((0,1.5,2.2),(14.14,5.71,.14),peach,.03)
for j in range(-17,18):box((j*.4,1.52,2.273),(.016,5.59,.009),wood)
box((0,-1.107,2.286),(14,.22,.016),brass)
for x in range(-6,7):box((x,-1.364,2.064),(.68,.09,.135),chalk)
C=collection('03   Shelter')
box((-1,2.20,3.78),(7.9,3.04,3.03),cream,.045)
box((-1,2.2,2.71),(8.02,3.14,.83),teal,.02)
for j in range(18):
    z=3.16+.117*j
    box((-1,.676,z),(7.88,.028,.019),peach)
    box((2.957,2.2,z),(.028,3,.019),peach)
for x in [-4.15,-2.61,-.97,.69,2.18]:
    door=x==-.97
    z=3.49 if door else 3.94;h=2.44 if door else 1.44
    box((x,.62,z),(1.21,.16,h+.14),wood,.028)
    box((x,.525,z),(1.04,.1,h),glass if x==.69 else window,.012)
    box((x,.45,z),(.052,.056,h),chalk)
    box((x,.444,z+.16),(1.04,.05,.057),chalk)
    box((x,.52,z-h/2),(1.29,.38,.11),chalk,.022)
for j in [1.54,2.66]:
    box((2.99,j,3.91),(.12,.85,1.46),teal,.02)
    box((3.06,j,3.91),(.06,.72,1.28),window,.012)
    box((3.10,j,3.94),(.04,.72,.044),chalk)
for side in [-1,1]:
    x=-1+side*3.95
    mesh('Gable',[(x,.68,5.24),(x,3.72,5.24),(x,2.20,6.71)],[(0,1,2)],panel)
    for j in range(-3,4):
        y=2.2+j*.35;z=6.65-abs(j)*.34
        rod((x+side*.018,y,5.26),(x+side*.018,y,z),.044,teal)
    ang=-side*atan2(1.59,2.18)
    box((-1,2.2+side*1.09,5.96),(9,2.76,.18),teal,.045,r=(ang,0,0))
    for i in range(23):
        box((-5.37+.397*i,2.2+side*1.09,6.061),(.047,2.73,.064),rib,.012,r=(ang,0,0))
    box((-1,2.2+side*2.19,5.11),(9.14,.15,.25),cream,.04)
rod((-5.55,2.2,6.79),(3.55,2.2,6.79),.109,rib)
box((1.55,2.9,6.6),(.59,.58,1.53),clay,.03)
box((1.55,2.9,7.33),(.75,.74,.17),cream,.032)
box((-1,-.095,4.93),(3.82,.16,.63),ink,.075)
word('B A Y    0 7',(-1,-.184,4.94),.41,cream)
for x in [-4.8,-1.94,1.78,4.66]:
    box((x,-.255,3.54),(.11,.11,2.49),teal,.016)
    rod((x,-.24,4.15),(x+.44,-.23,4.72),.046,teal)
box((.32,.114,4.81),(10.93,1.5,.13),rib,.022,r=(.10,0,0))
for x in [-4.02,3.93,5.86]:
    for y in [0,.17,.34]:box((x,y,2.76),(1.55,.15,.084),wood,.021)
    for z in [2.94,3.13]:box((x,.41,z),(1.55,.083,.145),wood,.019)
    for dx in [-.59,.59]:box((x+dx,.18,2.53),(.106,.43,.48),ink,.025)
for x,y in [(-5.91,.81),(5.91,2.26),(4.26,3.37),(-5.89,3.47)]:
    box((x,y,2.62),(.77,.77,.69),clay,.04)
    rod((x,y,2.94),(x,y,4.13),.12,wood)
    for j in range(7):
        a=j*2.4
        rock(x+.41*cos(a),y+.44*sin(a),4.35+.45*sin(7*a),.65,leaf if j%4==0 else moss)
for x in [-6.58,6.58]:
    rod((x,-.56,2.27),(x,-.56,5.5),.066,ink)
    rod((x,-.56,5.5),(x,-.87,5.5),.056,ink)
    rod((x,-.87,5.2),(x,-.87,5.45),.156,lamp)
    rod((x,-.87,5.45),(x,-.87,5.54),.22,teal)
C=collection('04   Local train')
train=obj('EXPRESS',None,loc=(0,-2.5,1.93))
def car(x,y,z,u,v,w,m,b=0):
    return box((x,y,z),(u,v,w),m,b,train)
car(0,0,.41,8.73,1.51,.43,ink,.12)
car(0,0,1.18,9.10,1.98,1.37,clay,.17)
car(0,0,2.07,9.12,2,1.32,cream,.16)
car(0,0,2.79,9.1,2.05,.32,stone,.145)
car(0,0,2.89,8.84,1.76,.19,gray,.08)
for x in [-3,-1,1,3]:
    car(x,0,3.06,1.23,.84,.2,gray,.06)
    for i in range(6):car(x-.42+i*.17,0,3.17,.079,.66,.04,stone,.01)
for sign in [-1,1]:
    y=sign*1.001
    for j in range(-4,5):
        x=j*.942
        car(x,y,2.119,.865,.055,.89,ink,.024)
        car(x,y*1.033,2.13,.78,.05,.785,window,.021)
        car(x,y*1.063,2.322,.78,.017,.037,gray)
        if abs(j)==3:
            car(x,y,1.071,.89,.052,1.15,ink,.017)
            car(x,y*1.032,1.071,.83,.028,1.11,clay,.01)
            car(x,y*1.07,1.57,.033,.018,1.97,ink)
    car(0,y*1.062,1.23,8.97,.035,.074,brass)
    car(0,y*1.063,1.10,8.96,.03,.03,chalk)
    for x in [-3.52,-2.41,2.41,3.52]:
        rod((x,y*.487,.331),(x,y*.836,.331),.331,ink,train,20)
        rod((x,y*.836,.331),(x,y*.86,.331),.168,gray,train,20)
    if sign<0:word('07',(0,-1.07,.887),.28,cream,train)
    for u in [-1,1]:
        car(sign*4.554,u*.433,2.15,.076,.81,.896,ink,.032)
        car(sign*4.598,u*.433,2.15,.044,.705,.783,window,.014)
        rod((sign*4.5,u*.571,1.102),(sign*4.627,u*.571,1.102),.201,ink,train)
        rod((sign*4.626,u*.571,1.102),(sign*4.657,u*.571,1.102),.154,lamp,train)
    car(sign*4.577,0,.50,.219,1.89,.186,stone,.052)
C=collection('05   Shot design')
world=bpy.data.worlds.new('Soft sky');world.use_nodes=True;s.world=world
sky=world.node_tree.nodes.get('Background')
sky.inputs[0].default_value=(.66,.83,1,1);sky.inputs[1].default_value=.90
sun=bpy.data.lights.new('Apricot sun','SUN');sun.energy=4.5;sun.color=(1,.716,.484);sun.angle=.14
obj('Light',sun,rot=Vector((5,7,-8)).to_track_quat('-Z','Y').to_euler())
cam=obj('Editorial camera',bpy.data.cameras.new('Shift lens'));s.camera=cam;cam.data.type='ORTHO'
cam.data.clip_end=300
for frame in range(1,241):
    t=(frame-1)/24
    x=-22+4.40*t
    if t<3.5:
        u=t/3.5;target=Vector((-.72+.72*u,.2,2.56));direction=(12-4*u,-19,12.5);wide=25-4.9*u
    elif t<6.75:
        u=(t-3.5)/3.25;target=Vector((x*.77+1.16,-1.82,3.61));direction=(13,-16,5.1+2.9*u);wide=12.88+1.74*u
    else:
        u=(t-6.75)/3.25;target=Vector((1.75-u*1.75,.5,2.62));direction=(8+5*u,-14,16+2*u);wide=21+4.7*u
    sea.location.x=t*.21
    sea.keyframe_insert(data_path='location',frame=frame)
    train.location.x=x;train.keyframe_insert(data_path='location',frame=frame)
    cam.location=target+Vector(direction)*1.7
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=wide
    for o,k in [(cam,'location'),(cam,'rotation_euler'),(cam.data,'ortho_scale')]:o.keyframe_insert(data_path=k,frame=frame)
s.render.engine='CYCLES';s.cycles.samples=6;s.cycles.max_bounces=3
s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=False
s.render.use_persistent_data=True;s.render.fps=24;s.frame_start=1;s.frame_end=240
s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.filepath='//images/B_';s.render.use_overwrite=False;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
for f,k in [(1,'Salt air'),(85,'Passing'),(163,'Waterline')]:s.timeline_markers.new(k,frame=f)
s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
print('COAST',len(s.objects))

