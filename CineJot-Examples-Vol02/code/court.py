"""Simulated shot. Metres on an illustrative court, origin at net centre."""
from draw import *
from PIL import ImageChops
import csv
dark='#102a29';white='#fff4e6';lime='#e0ff4e';chalk='#ffe8d0'
half=4.115;line=.05;inside=.18;impact=half-inside;depth=10.74
seed=np.random.default_rng(91)
grain=Image.fromarray(np.clip(seed.normal(127,6,(720,1280)),0,255).astype('uint8')).convert('RGB')
def fly(u):
    # Time dilation in both views. A 1.35s free flight is shown over two seconds.
    return (-2.77+(impact+2.77)*u,-10.23+(depth+10.23)*u,.034+(1-u)*1.7+4.905*1.35**2*u*(1-u))
def progress(t):
    if t<4.35:return clamp((t-.85)/2)
    return .918+.082*clamp((t-4.35)/(7.1-4.35))
def screen(t,x,y,z):
    if t<4.35:
        k=1/(1-.023*y)
        return (626+x*61*k,329+(y*17.34-z*56)*k)
    # Top view. No parallax in the orthographic replay.
    scale=300+334*ease(t,4.35,7.1)
    return 868+scale*(x-half),416+(y-depth)*scale+158*ease(t,7.1,4.35)
def prepare(out,fps,frames):
    with (out/'trajectory.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f);w.writerow(['frame','seconds','view','u','x_m','y_m','z_m','screen_x','screen_y','status'])
        for j in range(frames):
            t=j/fps;u=progress(t);x,y,z=fly(u)
            w.writerow([j,round(t,6),'court' if t<4.35 else 'overhead',round(u,6)]+[round(v,6) for v in [x,y,z,*screen(t,x,y,z)]]+['simulated'])
def ball(a,x,y,r):
    a.dot(x,y,r,dark);a.dot(x,y,r*.92,'#baca20')
    a.dot(x-r*.13,y-r*.14,.78*r,lime)
    a.line(bz((x-.62*r,y-.73*r),(x+.27*r,y-.46*r),(x-.27*r,y+.36*r),(x+.64*r,y+.68*r)),'#ffffde',r*.17)
def field(a,t):
    P=lambda x,y,z=0:screen(t,x,y,z)
    def quad(x0,x1,y0,y1,col):
        a.poly([P(x0,y0),P(x1,y0),P(x1,y1),P(x0,y1)],col)
    if t>=4.35:
        quad(half,half+3,7,13,'#a7442d')
        quad(half-line,half,7,13,white)
        return
    for j in range(-8,8):
        quad(-10,10,j*2,(j+1)*2,'#c35835' if j%2 else '#c85c38')
    quad(-5.485,5.485,-11.885,11.885,'#d96c42')
    for j in range(-5,5):
        if j%2==0:quad(-5.47,5.47,j*2.37,(j+1)*2.37,'#d66940')
    for x in [-5.485,-half,0,half,5.485]:
        l=11.885 if x else 6.4
        a.line([P(x,-l),P(x,l)],white,3 if x else 2.6)
    for y in [-11.885,-6.4,6.4,11.885]:
        l=5.485 if abs(y)>7 else half
        a.line([P(-l,y),P(l,y)],white,3 if abs(y)<9 else 4)
        if abs(y)>7:a.line([P(0,y),P(0,y*.975)],white,3)
    for j in [-1,1]:
        for i in range(6):
            x=j*(5.96+i*.32)
            a.line([P(x,9),P(x+j*.31,8)],'#ad4c32',9)
    # Net, fence shadow, white tape
    for i in range(100):
        x=-6.09+i*.123
        a.line([P(x,0),P(x+.29,.9)],'#ac4c2f',1)
        a.line([P(x,0),P(x,0,.92+.16*(x/6.09)**2)],'#633428',1.45)
    for j in range(9):
        a.line([P(k/10,0,(.92+.16*(k/61)**2)*j/8) for k in range(-61,62)],'#773d2d' if j<8 else white,1.5 if j<8 else 5)
    for x in [-6.1,6.1]:
        a.line([P(x,0),P(x,0,1.15)],dark,10);a.line([P(x,0,1.13),P(x,0,1.22)],white,10)
def frame(t):
    close=t>=4.35
    a=Art(1280,720,'#d66a40' if close else '#bd5738')
    field(a,t)
    P=lambda x,y,z=0:screen(t,x,y,z)
    u=progress(t);x,y,z=fly(u)
    X,Y=P(x,y,z);U,V=P(x,y)
    I,J=P(impact,depth)
    if close:
        a.line([(I,J-43),(I,J+43)],chalk,1.5)
        a.line([(I-43,J),(I+43,J)],chalk,1.5)
        a.oval(I,J,36,36,None,chalk,1.5)
    else:
        a.oval(*P(-2.77,-10.23),20,8,None,lime,2)
        for ii in range(0,int(86*u),3):
            a.line([P(*fly(v/86)[:2]) for v in (ii,ii+1)],'#a34a31',2.5)
        if u<1:a.oval(U,V,10,3,'#8e442a')
    if u>0:
        us=np.linspace(max(.878 if close else 0,u-(.12 if close else 1)),u,110)
        pts=[P(*fly(v)) for v in us]
        for j in range(109):
            f=j/109
            a.line(pts[j:j+2],blend('#dc8e60',lime,f),(.5+f)*(4 if not close else 5))
    if close:
        # A projected shadow converges on the overhead marker at contact.
        a.oval(X+z*119,Y+z*158,24,20,'#994429')
    if u>=1:
        r=ease(t,7.1 if close else 2.85,7.62 if close else 3.28)
        a.oval(I,J,20+58*r,(20+58*r)*(.42 if not close else 1),None,blend(lime,'#df975e',r),5-3*r)
    ball(a,X,Y,22 if close else 9+(y+10)*.21)
    if close:
        b=ease(t,7.2,7.58)
        if b>0:
            a.line([(I,J-34),(I,J-147*b-34)],white,2)
            a.line([(I,J-134),(I+(868-I)*b,J-134)],white,3)
            for k in [I,868]:a.line([(k,J-145),(k,J-123)],white,3)
            if b>.76:
                a.box(698,199,210,63,dark,4)
                a.text(803,229,'18 cm',43,lime,'black','mm')
        if b>.001:
            a.box(-455+455*b,193,464,305,dark,5)
            a.text(-387+455*b,290,'IN',146,lime,'num')
            a.text(-383+455*b,408,'界内',54,white,'bold')
            a.text(-382+455*b,462,'球心距单打边线外沿 18 cm',25,white)
        a.text(935,360,'OUT',73,'#edac83','num')
        a.text(937,427,'界外',31,'#edac83')
        for yy in range(153,614,18):a.line([(875,yy),(897 if (yy-153)%90==0 else 886,yy)],chalk,1.7)
    # Fixed broadcast graphics
    a.box(47,43,282,62,dark,3)
    a.box(47,43,9,62,lime)
    a.text(77,74,'落点回放' if close else '飞行轨迹',26,white,'bold')
    a.text(213,74,'02 / 02' if close else '01 / 02',23,lime,'mono')
    a.box(978,43,255,62,dark,3)
    a.dot(1001,74,6,lime)
    a.text(1020,74,'模拟轨迹',23,white,'bold')
    a.text(1130,75,'SIM',28,lime,'black')
    for i in range(3):a.line([(1194+i*9,82),(1201+i*9,65)],white,3)
    a.text(53,650,'S L O W    M O T I O N' if close and u<1 else 'F R E E Z E' if u==1 else 'S I N G L E S',21,white,'black')
    a.box(54,674,1171,4,'#92402a')
    a.box(54,674,1171*(t/10),4,lime)
    if 4.135<t<4.58:
        for j,c in enumerate([dark,lime]):
            x0=lerp(-1050,1880,clamp((t-4.135)/.445))-(65 if j else 0)
            a.poly([(x0,0),(x0+700,0),(x0+448,720),(x0-252,720)],c)
    return ImageChops.add(a.end(),grain,offset=-127)
