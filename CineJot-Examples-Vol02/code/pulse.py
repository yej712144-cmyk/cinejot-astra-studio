"""Three variations on a torus, using measured band energy from score.wav."""
from draw import *
import sys,subprocess as sp
import cv2
cv2.setNumThreads(1)
def prepare(out,fps,frames):
    global levels,rate
    rate=fps
    with (out/'bands.csv').open('wb') as dest:
        sp.run([sys.executable,'-B',str(Path(__file__).resolve().parent/'engine/audio_map.py'),
            'score.wav','--seconds','12','--window-ms','10'],cwd=out,stdout=dest,check=True)
    bands=np.genfromtxt(out/'bands.csv',delimiter=',',skip_header=1,ndmin=2)
    if bands.shape[0]<1200 or bands[-1,1]<240:raise ValueError('Need at least 12 s of music')
    rms=np.sqrt(np.maximum(bands[:1200,3:],0))
    rms=np.clip(rms/np.maximum(1e-7,np.percentile(rms,97,axis=0)),0,1.18)
    levels=np.zeros((frames,3))
    for i in range(frames):
        raw=rms[round(i*100/fps):round((i+1)*100/fps)].max(axis=0)
        levels[i]=np.maximum(levels[i-1]*[.76,.82,.63],raw)
    np.savetxt(out/'levels.csv',np.c_[np.arange(frames),np.arange(frames)/fps,levels],fmt=['%d']+['%.6f']*4,delimiter=',',header='frame,seconds,bass,mid,treble',comments='')

rng=np.random.default_rng(44)
n=960
# Each strand keeps its identity across the three sections.
u,v=np.meshgrid(np.linspace(0,2*pi,648,endpoint=False),np.linspace(0,2*pi,73,endpoint=False))
u=u.ravel().astype('f');v=v.ravel().astype('f')
p=rng.normal(0,1,u.size).astype('f');q=rng.normal(0,1,u.size).astype('f')
noise=rng.uniform(0,1,u.size).astype('f')
twist=2*pi*noise
a0=np.array([.055,.68,.8],dtype='f')
a1=np.array([1,.19,.069],dtype='f')
a2=np.array([.64,.13,.69],dtype='f')
bg=np.zeros((n,n,3),np.float32)
Y,X=np.mgrid[:n,:n]
bg[:]=np.array([.009,.012,.033])+np.exp(-((X-490)**2+(Y-490)**2)/305**2)[:,:,None]*[.024,.019,.064]
def frame(t):
    low,mid,hi=map(float,levels[min(len(levels)-1,int(t*rate+.00001))])
    f=ease(t,3.56,4.44);g=ease(t,7.53,8.44)
    a=u+.46*t
    b=v-1.41*t+2*u+.47*np.sin(6*u+t)
    # helix, twisting wave, radial rosette
    R0=239+(60+32*low)*np.cos(b)+27*np.sin(5*a+t+v*.012)
    Z0=87*np.sin(b)+37*np.cos(3*a+.5*t)
    R1=188+153*np.cos(b+.47*np.sin(5*a+t))*.76+34*np.sin(2*a-1.3*t+v)
    Z1=(129+30*low)*np.sin(b+u)+71*np.sin(4*a+1.3*t)
    R2=(224+77*np.cos(8*a+t+np.sin(v)*1.7))*(.78+.30*np.cos(b)) + 32*np.sin(v*3+2*a)
    Z2=(38+95*mid)*np.sin(8*a+v+1.41*t)+35*np.cos(3*b+t)
    R=((1-f)*R0+(f-g)*R1+g*R2)*(.951+.112*low)
    Z=(1-f)*Z0+(f-g)*Z1+g*Z2
    # A small, dispersed group of bright points responds to percussion.
    dust=(noise**14)*(20+64*hi)
    R+=p*(.78+dust);Z+=q*(1.2+dust)
    X=R*np.cos(a);Y=R*np.sin(a)
    tilt=.62*np.sin(.8*t)+.46*(f-g)
    yy=Y*cos(tilt)-Z*sin(tilt);zz=Y*sin(tilt)+Z*cos(tilt)
    phase=-.35+.12*sin(.74*t)
    mag=1080/(1070-zz)
    x=480+mag*(X*cos(phase)-yy*sin(phase));y=480+mag*(X*sin(phase)+yy*cos(phase))
    chroma=(.5+.5*np.sin(2*u+v+.37*t+1.6*np.cos(3*a-t)))**2
    color=a0+(a1-a0)*chroma[:,None]
    color+=((a2-a0)[None,:]*np.maximum(0,np.cos(3*u-.8*t))[:,None])*(.24+.7*f)
    white=.05+.42*(.5+.5*np.cos(13*u+2*t+v*3.0))**14+.7*hi*(noise>.95)
    color=np.maximum(color+.56*white[:,None],.015)
    power=(.42+.33*mid+.16*hi)*(.7+.52*np.sin(8*v+u*3+t)**4)*np.clip(mag**2,.34,1.8)
    power*=.67+.27*p*p+noise**26*(.72+hi)
    ok=(x>3)&(y>3)&(x<n-4)&(y<n-4)
    x=x[ok];y=y[ok];color=color[ok]*power[ok,None]
    ix=x.astype(np.int32);iy=y.astype(np.int32)
    dx=(x-ix).astype('f');dy=(y-iy).astype('f')
    field=np.zeros((n*n,3),np.float32)
    for j,w in [(0,(1-dx)*(1-dy)),(1,dx*(1-dy)),(n,(1-dx)*dy),(n+1,dx*dy)]:
        np.add.at(field,iy*n+ix+j,color*w[:,None])
    field=field.reshape(n,n,3)
    silk=cv2.GaussianBlur(field,(7,7),.92)
    sm=cv2.resize(field,(240,240),interpolation=cv2.INTER_AREA)
    halo=cv2.GaussianBlur(sm,(23,23),4)
    glow=cv2.GaussianBlur(cv2.resize(halo,(60,60),interpolation=cv2.INTER_AREA),(21,21),4.1)
    raw=.94*field+2.45*silk+cv2.resize(halo,(n,n))*1.1+cv2.resize(glow,(n,n))*1.04
    out=bg+(1-np.exp(-raw))*np.array([.98,.96,.947],dtype='f')
    return Image.fromarray((np.clip(out,0,1)*255).astype('uint8'))
