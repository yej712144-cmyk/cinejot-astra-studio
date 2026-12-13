"""An illustrated prototype. No system UI, screenshots or online service needed."""
from draw import *
from PIL import ImageChops
import random
paper='#fbf8ed';ink='#1b3c34';quiet='#6a7666';red='#c3462b'
hues=['#ecdfb9','#d9e4e2','#f0dfb3']
titles=['虞美人','靛蓝','暖阳'];en=['Papaver','Indigo','Amber']
def heart(a,cx,cy,r,c,full=True):
    def P(x,y):return cx+r*x,cy+r*y
    p=bz(P(0,1),P(-2,-.44),P(-.54,-1.47),P(0,-.56))+bz(P(0,-.56),P(.54,-1.47),P(2,-.44),P(0,1))
    if full:a.poly(p,c)
    else:a.line(p,c,3)
def back(a,x,y):
    a.dot(x,y,36,paper);a.line([(x+6,y-14),(x-9,y),(x+6,y+14)],ink,4)
def tap(a,x,y,t,at):
    u=(t-at)/.36
    if -.48<u<1:
        r=21+24*ease(u,0,1)
        c=blend('#ab462d',paper,abs(u)*.7)
        a.oval(x,y,r,r,None,c,4);a.dot(x,y,11*(1-ease(u,0,.45)),'#ffffff')
def leaf(a,x,y,x1,y1,w,f):
    angle=atan2(y1-y,x1-x);nx=w*sin(angle);ny=-w*cos(angle)
    pts=[(lerp(x,x1,u)+nx*sin(pi*u)**.85,lerp(y,y1,u)+ny*sin(pi*u)**.85) for u in np.linspace(0,1,24)]
    a.poly(pts+[(lerp(x,x1,.6)-nx*.64,lerp(y,y1,.6)-ny*.64),(x,y)],f)
    a.line([(x,y),(lerp(x,x1,.88),lerp(y,y1,.88))],'#a5ae6d',1.6)
def bloom(a,x,y,r,k,theta,seed):
    g=random.Random(seed)
    palettes=[['#ce3422','#ed5531','#f67749','#cd3928','#b72420','#ff6337'],
              ['#405588','#7686b4','#889ada','#40549c','#4357a0','#6b83bd'],
              ['#ee8b18','#e1a21c','#f9b424','#fac443','#faab24','#e98f12']]
    def point(u,v):return (x+u*r*sin(v),y-u*r*cos(v)*.78)
    N=[6,8,20][k]
    for i in range(N):
        b=i*2*pi/N+theta
        spread=[.71,.48,.195][k]
        H=g.uniform(.85,1.14)*(.7 if k==1 and i%2 else 1);f=palettes[k][i%6]
        tip=[point(H*(.94+.06*cos(t*2.4)+.025*sin(9*t)+.013*sin(33*t)),b+spread*t) for t in np.linspace(-1.,1.,60)]
        a.poly(bz((x,y),point(.51,b-1.2*spread),point(.83,b-1.4*spread),tip[0])+tip+
               bz(tip[-1],point(.82,b+1.45*spread),point(.55,b+1.15*spread),(x,y)),f)
        for j in range(7):
            v=b+spread*(j/4-1)
            a.line(bz((x,y),point(.4,v+.1),point(.6,v-.05),point(g.uniform(.58,.81)*H,v)),blend(f,'#fff7c5',.34),1.2)
    for j in range(36):
        b=j*2.4
        p=point(.24+g.random()*.1,b)
        a.line([(x,y),p],'#452e20',2);a.dot(*p,r*.023,'#4b3222')
    a.dot(x,y,r*.153,ink)
    for j in range(16):a.dot(*point(.13,j*pi/8),r*.018,'#f8c75a')
@lru_cache(maxsize=4)
def painting(k):
    a=Art(720,760,hues[k])
    a.dot(371,363,253,blend(hues[k],paper,.43))
    for x,y,r,base,bend in [(203,437,93,460,-119),(528,389,105,361,146),(351,258,171,417,-43)]:
        a.line(bz((base,813),(base+bend,646),(x+bend,497),(x,y)),ink,6)
    for j,(x,y,x1,y1,w) in enumerate([(427,762,134,674,38),(412,705,238,532,33),(336,749,479,499,35),(477,700,639,531,24),(494,555,583,529,14),(253,645,129,521,18),(389,565,288,425,14)]):
        leaf(a,x,y,x1,y1,w,['#587339','#34573a','#76933c'][j%3])
    a.line(bz((329,764),(212,380),(109,133),(175,235)),ink,3)
    a.oval(176,237,15,32,'#688044')
    for j,(x,y,r) in enumerate([(203,437,93),(528,389,105),(351,258,167)]):
        bloom(a,x,y,r,k,j*.64,j+72)
    g=Image.fromarray(np.clip(np.random.default_rng(102+k).normal(127,8,(1520,1440)),0,255).astype('uint8')).convert('RGB')
    return ImageChops.add(a.im,g,offset=-127)
def card(a,x,y,w,h,k,corner=30,zoom=1):
    W,H=int(w*2),int(h*2);img=painting(k)
    sc=max(W/img.width,H/img.height)*zoom
    dx=(img.width-W/sc)/2;dy=(img.height-H/sc)*.39
    img=img.resize((W,H),Image.Resampling.BILINEAR,box=(dx,dy,min(img.width,dx+W/sc),min(img.height,dy+H/sc)))
    mask=Image.new('L',(W,H));ImageDraw.Draw(mask).rounded_rectangle((0,0,W-1,H-1),int(corner*2),fill=255)
    a.im.paste(img,(round(x*2),round(y*2)),mask)
def frame(t):
    a=Art(720,1280,paper)
    op=ease(t,1.52,2.21)*ease(t,6.1,5.64)
    fav=ease(t,3.92,4.1)
    col=ease(t,6.18,6.68)
    x=44-753*col
    a.text(x,85,'野签',61,ink,'song')
    a.text(x+148,90,'Field Notes',35,ink,'it')
    a.oval(645,83,23,23,None,ink,3);a.line([(662,100),(675,113)],ink,4)
    a.line([(44,154),(676,154)],'#d1d0bd',1.5)
    a.text(47,207,'今日花笺',32,blend(ink,quiet,col),'bold' if col<.5 else 'zh')
    a.text(229,207,'我的收藏',32,blend(quiet,ink,col),'bold' if col>.5 else 'zh')
    a.box(47+182*col,238,126,5,ink,2)
    if col<1:
        a.text(x,990,'虞美人',67,ink,'song');a.text(x+239,994,'Papaver',38,quiet,'it')
        a.text(x,1078,'在一阵风里，认出春天。',32,ink)
        heart(a,x+581,991,26,red if fav>.5 else ink,fav>.5)
        a.line([(x,1141),(x+630,1141)],'#cbcebd',2)
        a.text(x,1197,'四月手记',26,quiet)
        a.text(x+633,1197,'07   /   24',26,ink,'mono','rm')
    if col>0:
        xx=44+753*(1-col)
        a.box(xx,37,720,104,paper)
        a.text(xx,85,'花笺集',58,ink,'song')
        a.text(xx+630,91,'03',42,quiet,'serif','rm')
        for i in [2,1,0]:
            f=ease(t,6.45+.08*i,7.22+.09*i)
            X=xx+(0 if i==0 else 327*(i-1))
            Y=(291 if i==0 else 795)+(1-f)*98
            W,H=(632,385) if i==0 else (305,304)
            card(a,X,Y,W,H,i,24,1+.09*(1-f))
            a.text(X,Y+H+51,titles[i],42 if i==0 else 36,ink,'song')
            a.dot(X+W-47,Y+46,28,paper);heart(a,X+W-47,Y+47,15,red)
            if i==0:a.text(X+169,Y+H+51,en[i],31,quiet,'it')
    if col<1:
        y=286*(1-op);H=633+127*op;W=632+88*op
        if op>0:a.box(0,y+H-1,720,1300,paper)
        card(a,x-44*op,y,W,H,0,30*(1-op),1+.035*ease(t,0,1.5)+.055*ease(t,1.53,4.8))
        if op<.01 and col==0:
            a.text(x+36,340,'Nº 07',26,ink,'it')
            tap(a,435,693,t,1.52)
    if op>0:
        yy=y+H+69+46*(1-op)
        a.text(44,yy,'春日花笺     /     07',26,quiet)
        a.text(44,yy+90,'虞美人',69,ink,'song')
        a.text(282,yy+94,'Papaver',37,quiet,'it')
        a.line([(44,yy+157),(676,yy+157)],'#c9c9b3',2)
        a.text(44,yy+228,'风从坡上下来，',32,ink)
        a.text(44,yy+281,'薄薄的花瓣，先替我点了头。',32,ink)
        a.box(541,yy+29,135,123,blend(paper,'#f0e0c7',fav),36)
        heart(a,608,yy+70,26+9*exp(-((t-4.05)/.1)**2),red if fav>.1 else ink,fav>.1)
        a.text(608,yy+124,'已收藏' if fav>.1 else '收藏',24,red if fav>.1 else ink,'bold','mm')
        back(a,73,y+77)
        tap(a,608,yy+73,t,3.92);tap(a,73,y+77,t,5.64)
    tap(a,295,210,t,6.18)
    a.box(0,1216,720,64,paper)
    a.box(250,1245,220,9,ink,5)
    return a.end()
