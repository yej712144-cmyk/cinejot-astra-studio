"""Little rooftop astronomer. All body parts and the flight path share world space."""
from draw import *
import random
from PIL import ImageChops
night=grad(2560,1440,'#102149','#707ecc')
grain=Image.fromarray(np.clip(np.random.default_rng(64).normal(127,4,(720,1280)),105,148).astype('uint8')).convert('RGB')
ink='#10172e';rim='#e8a35b';sun='#fff3ba'
def spark(a,x,y,r,c,rot=0,k=4):
    a.poly([(x+r*(.39 if i%2 else 1)*sin(i*pi/k+rot),y-r*(.39 if i%2 else 1)*cos(i*pi/k+rot)) for i in range(2*k)],c)

def sky(t):
    a=Art(1280,720,night)
    g=random.Random(43)
    for i in range(165):
        x,y=g.uniform(10,1270),g.uniform(5,465)
        r=g.uniform(.4,2)*(.92+.55*sin(2.2*t+i*1.5))
        if i%10==0:spark(a,x,y,3*r,'#fff0c5',i*.3)
        else:a.dot(x,y,r,'#a3b9f9' if i%3 else '#ffedc4')
    # Crescent
    a.dot(164,122,56,'#364a84');a.dot(164,122,50,'#f7d8a4')
    a.dot(164,122,46,sun);a.dot(185,105,46,'#2a407a')
    for j in range(4):
        x=50+367*j+sin(j+t*.46)*22;y=[289,175,321,238][j]
        a.poly(bz((x-170,y+4),(x,y+2),(x-90,y-31),(x+4,y-22))+bz((x,y-22),(x+36,y-87),(x+94,y-12),(x+175,y-12)),['#5266a7','#3c5490','#5669aa','#445898'][j])
    for j,col in enumerate(['#4b5797','#394982','#263766']):
        pts=[(x,437+54*j-56*sin(.009*x+j*4)-40*sin(.005*x+1.4*j)) for x in range(-40,1340,7)]
        a.poly(pts+[(1320,750),(-40,750)],col)
    for j in range(3):
        x=-30
        while x<1340:
            w=g.uniform(48,87)+j*24;y=465+74*j+50*sin(x*.007)+g.uniform(-53,51);h=g.uniform(23,51)+j*9
            fill=g.choice([['#455790','#5966a6'],['#354573','#374e81'],['#25365e','#25365a']][j])
            roof=g.choice(['#252f5c','#963e49','#373463','#273462']) if j else '#444777'
            a.box(x,y,w,290,fill);a.box(x+9,y-h+6,10,h,roof)
            a.poly([(x-5,y),(x+w*.45,y-h),(x+w+6,y),(x+w*.45,y-7)],roof)
            a.line([(x-5,y),(x+w*.45,y-h),(x+w+6,y)],'#b48183' if j==2 else '#6868a0',2)
            for u in range(2):
                for v in range(2):
                    light=ease(t,8.8+(v+x/590)*.58,9.18+(v+x/590)*.58)
                    c=blend('#162849','#ffdd84',light if g.random()<.75 else 1)
                    a.box(x+w*(.2+.45*u),y+11+v*28,10+j*2,15+j*2,c,1)
            x+=w+g.random()*9
    return a.im

def frame(t):
    drop=ease(t,1.82,3.66);throw=ease(t,7.06,8.9)
    cozy=ease(t,3.18,4.52)*ease(t,8.32,6.69)
    a=Art(1280,720,sky(t))
    z=1.014+.05*ease(t,0,3.5)+.48*cozy-.06*ease(t,8.5,12)
    a.camera(z,(640-122*cozy,360+36*cozy))
    # terracotta parapet
    a.poly([(-60,560),(765,552),(980,741),(-20,790)],'#472b4a')
    for i in range(5):
        for j in range(-2,10):
            x=j*110+(i%2)*55;y=576+i*38
            if x>726+40*i:continue
            a.box(x,y,108,36,['#854450','#9a4950','#ae5551','#72394d'][(j+2*i)%4],6)
            a.line([(x+9,y+4),(x+96,y+3)],'#dc8064',2)
    a.box(-100,549,871,38,'#692f48',9)
    a.box(-100,540,874,32,'#c66455',9)
    a.box(-100,540,874,8,'#ffc786',3)
    a.oval(411,548,207,12,'#843b42')
    # head, shoulders and reaching paw absorb the weight at the catch
    catch=exp(-((t-3.82)/.154)**2);wind=exp(-((t-6.73)/.32)**2)
    leap=exp(-((t-7.16)/.21)**2);bob=3*sin(t*3.6)
    dy=bob+14*catch+26*wind-28*leap
    reach=ease(t,1.94,3.61)*ease(t,8.38,7.21)
    px=524+103*reach;py=519-72*reach+dy-54*leap
    sx=px-6+427*(1-drop)+350*throw
    sy=py-35-(1-drop)*507-58*sin(pi*drop)
    if t>7.06:
        sx=621+354*throw;sy=lerp(py-35,329,ease(t,7.06,7.18))-212*throw-77*sin(pi*throw)
    tail=[(x,y+sin(3*t+k*.016)*k*.125) for k,(x,y) in enumerate(
        bz((412,509),(338,511),(271,579),(218,491),50)+bz((218,491),(149,367),(110,475),(128,489),40))]
    a.line(tail,'#192043',38);a.dot(*tail[-1],19,ink);a.line(tail,ink,36)
    a.line(tail[-10:],rim,36);a.dot(*tail[-1],18,rim)
    x=439+17*drop+6*sin(.8*t);y=352+dy
    a.oval(430,466+dy/2,96,85-dy/2,ink)
    a.oval(453,477+dy/2,49,68-dy/2,'#f6d9ab')
    a.line(bz((493,443+dy),(514,516+dy),(px-34,py-9),(px,py)),ink,44);a.oval(px,py,28,20,'#ffe2b1')
    a.oval(382,530,36,19,ink);a.oval(505,534,33,15,ink)
    for xx in [372,382,498,508]:a.line([(xx,542),(xx-1,536)],'#687098',2)
    a.line(bz((401,411+dy),(463,462+dy),(392,518),(456,531)),ink,37)
    a.oval(457,533,20,15,'#ffe2b1')
    # folded red scarf
    a.poly(bz((407,423+dy),(352,388),(317,491),(243,414+24*sin(t*3)))+[(259,451),(247,465)]+bz((247,465),(324,506),(355,425),(407,454+dy)),'#e05c43')
    a.oval(446,420+dy,77,27,'#e24b3c')
    a.dot(469,438+dy,12,'#ffc044');a.line([(461,439+dy),(477,437+dy)],'#b76a43',3)
    for k in [-1,1]:
        a.poly([(x+40*k,y-62),(x+101*k,y-125-6*sin(t*2+k)),(x+102*k,y-2)],ink)
        a.poly([(x+61*k,y-64),(x+92*k,y-102),(x+88*k,y-44)],'#db795e')
    a.oval(x,y,115,88,ink)
    a.line(bz((x+104,y-42),(x+126,y-6),(x+114,y+49),(x+58,y+73)),blend('#404879',rim,reach),3)
    blink=min(1,max(exp(-((t-u)/.073)**2) for u in [1.22,3.81,5.2,7.07,10.24]))
    for k in [-1,1]:
        X=x+18+40*k;Y=y-6
        a.oval(X,Y,23,31*(1-blink)+1,'#fee490')
        angle=atan2(sy-Y,sx-X)
        a.oval(X+10*cos(angle),Y+12*sin(angle)*(1-blink),11,17*(1-blink),'#16203e')
        a.dot(X+10*cos(angle)-3,Y+12*sin(angle)*(1-blink)-7,4*(1-blink),sun)
        a.oval(x+17+69*k,y+26,10,4,'#b75850')
        for j in range(3):a.line([(x+k*87,y+j*8+19),(x+k*(146-j*3),y+j*19+4)],'#d9b996',1.5)
        a.line(bz((x+20,y+29),(x+21,y+40),(x+33*k+17,y+39),(x+20*k+20,y+29)),'#fedba4',2)
    a.poly([(x+12,y+22),(x+29,y+22),(x+20,y+30)],'#f78770')
    # star, afterglow and celebration
    if t>1.82:
        if drop<1 or (0<throw<1):
            for i in range(1,19):
                u=i/18
                a.dot(sx+(1 if drop<1 else -1)*u*96,sy-u*(102 if drop<1 else -71),4*(1-u),'#fbe1a6')
        X,Y=a.xy(sx,sy);rad=a.n(120+16*sin(6*t))
        glow=Image.radial_gradient("L").resize((rad*2,rad*2)).point(lambda v:int(104*max(0,1-v/178)**2))
        a.im.paste((255,190,69),(X-rad,Y-rad,X+rad,Y+rad),glow)
        r=32+4*sin(6*t)+10*catch
        spark(a,sx,sy,r*1.22,'#ffba48',-2*(1-drop)+throw*3,5);spark(a,sx,sy,r,sun,-2*(1-drop)+throw*3,5)
        for u in [3.66,5,8.82]:
            f=clamp((t-u)/(.65 if u<8 else 1.6))
            R=(106 if u<8 else 253)*ease(f)
            if 0<f<1:
                for j in range(13):
                    spark(a,sx+R*sin(j*2.4),sy-R*cos(j*2.4),9*sin(f*pi),sun,j*2)
    return ImageChops.add(a.end(),grain,offset=-127)
