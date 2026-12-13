"""Five original synthetic scores. No sample libraries, microphones or network."""
from pathlib import Path
import wave,numpy as np
sr=48000
tau=2*np.pi
def make(name,seconds,path):
    y=np.zeros((round(sr*seconds),2));rng=np.random.default_rng(1979)
    def event(at,x,pan=0):
        i=round(sr*at)
        if i>=len(y):return
        assert i>=0
        x=x[:len(y)-i]
        pan=np.clip(pan,-.92,.92)
        y[i:i+len(x)] += x[:,None]*np.array([np.sqrt(1-pan),np.sqrt(1+pan)])
    def T(d):return np.arange(round(sr*d))/sr
    def hz(m):return 440*2**((m-69)/12)
    def n(at,m,l=.16,dec=.32,pan=0,kind='key'):
        f=hz(m);t=T(min(5.6,dec*6))
        body=np.zeros_like(t)
        harm={'key':[(1,.83),(2.003,.3),(3.004,.08),(5.01,.06)],'bell':[(1,.61),(2.001,.41),(2.99,.11),(5.36,.108)],'pad':[(1,.63),(1.006,.32),(2.003,.19),(3.001,.09)],'sub':[(1,.9),(2,.132),(3,.031)],'pluck':[(1,.76),(2.007,.15),(3,.24),(4,.14)]}
        for r,k in harm[kind]:
            body+=np.sin(tau*f*t*r)*k*np.exp(-t*r**.51/dec)
        event(at,body*l*(1-np.exp(-t/(.23 if kind=='pad' else .003))),pan)
    def dust(at,d,vol,smooth=1,high=False,pan=0):
        t=T(d);q=rng.normal(size=len(t))
        if smooth>1:q=np.convolve(q,np.ones(smooth)/smooth**.5,'same')
        if high:q=np.diff(q,prepend=0)
        event(at,q*np.exp(-t/d*7)*vol,pan)
    def sweep(at,d,f0,f1,vol,pan=0):
        t=T(d)
        event(at,np.sin(tau*(t*f0+(f1-f0)*.5*t*t/d))*np.sin(np.pi*t/d)**2*vol,pan)
    def thud(at,level,pan=0):
        t=T(.4)
        event(at,level*np.sin(tau*(t*48+4.9*(1-np.exp(-t*39))))*np.exp(-t*12),pan)
    if name=='bay':
        t=T(seconds)
        for direction in [-1,1]:
            q=np.convolve(rng.normal(size=len(t)),np.ones(57)/57**.5,mode='same')
            event(0,q*(.012+.018*np.sin(t*1.2+direction)**2)*np.minimum(1,t*3),.63*direction)
        for i,m in enumerate([69,73,76,80,78,76,73,71]):
            n(.27+i*.43,m,.079,.85,(-1)**i*.4)
        for at,m in [(2.0,84),(2.5,81),(7.6,76),(8.04,73),(8.52,69)]:n(at,m,.22,.59,.2,'bell')
        for i in range(24):
            at=1.65+i*.28;v=.12*np.exp(-((at-5.2)/2.1)**2);p=(at-5.2)/3.65
            for offset in (0,.069):
                dust(at+offset,.11,v*.9,6,False,p)
                n(at+offset,46+i%2,v*1.5,.047,p,'pluck')
        event(0,.064*np.sin(tau*(t*88-1.4*t*t))*np.exp(-((t-5)/2.27)**2))
        for m in [45,52,61,64]:n(6.8,m,.11,1.6,kind='pad')
    if name=='flight':
        for i,base in enumerate([48,45,41,43,48]):
            t=i*2.4
            for j,v in enumerate([0,7,14,16 if base!=45 else 15]):
                n(t+.05*j,base+v,.077,1.24,j*.22-.32,'pad')
            for j,iv in enumerate([12,19,24,26,28 if base!=45 else 27,19]):
                n(t+j*.4,base+iv,.14 if j%3==0 else .072,.36,(-1)**j*.4,'pluck')
        for t,m in [(1.2,91),(1.45,88),(3.66,79),(3.78,84),(5.04,88),(6.91,79),(7.09,84),(7.24,88),(8.85,93),(9.08,91),(9.35,88),(9.62,84),(10.02,79),(10.42,76)]:
            n(t,m,.128,.51,.35,'bell')
        sweep(1.8,1.87,1480,364,.043,.5)
        sweep(6.75,1.29,350,1090,.059,.16)
    if name=='note':
        for i,root in enumerate([50,46,53,48,50]):
            for j,interval in enumerate([0,7,12,16 if i!=0 else 15]):
                n(i*1.86+j*.066,root+interval,.095,1.12,j*.21-.31,'key')
        for j,m in enumerate([69,72,76,77,76,72,69,65,67,70,74,77,81,77,72,69]):
            n(.28+j*.482,m,.098,.28,(j%3-1)*.38,'pluck')
        for t in [1.52,3.92,5.64,6.18]:
            dust(t,.13,.048,2);n(t,86,.155,.16,.2,'bell')
        n(6.42,93,.11,.5,.36,'bell')
    if name=='pulse':
        for i in range(24):
            t=i*.5
            if i not in [6,7,14,15,22,23]:thud(t,.49)
            if i%2==1 and i<22:dust(t,.24,.14,4)
            if i>=4 and i<22:
                for j in range(2):
                    dust(t+j*.25,.082,.031 if j==0 else .05,1,True,(-1)**j*.56)
            m=[38,38,34,34,41,36][i//4]
            if i<23:n(t+.07,m,.18,.19,0,'sub')
            if i>=6:
                for j in range(2 if 16<=i<22 else 1):
                    p=[62,69,77,72,65,69,74,81,69,74,77,84][(i+j*3)%12]
                    n(t+j*.25,p,.189,.25,(-1)**i*.49,'key')
        for at in [3.4,7.2]:
            t=T(.66);event(at,rng.normal(size=len(t))*.052*(t/.66)**2)
        for at in [0,4,8]:
            for j,m in enumerate([50,57,65,72]):n(at,m,.112,1.75,.3-j*.22,'pad')
    if name=='court':
        t=T(seconds)
        for i in range(20):
            if 6<=i<8:continue
            if i%2==0:thud(i*.5,.21)
            n(i*.5+.24,[41,41,48,39,46][i%5],.124,.117,kind='sub')
            dust(i*.5+.25,.155,.022,1,True,.4)
        for at,m in [(.85,68),(2.85,62),(7.1,62)]:
            for j,v in enumerate([0,6,14,20]):n(at,m+v,.141/(1+j*.6),.074,-.28 if at<1 else .35,'pluck')
            dust(at,.14,.077,5,False,.36)
        sweep(4.15,.44,310,690,.046)
        n(7.38,81,.11,.23,.1,'bell');n(7.5,88,.102,.32,.3,'bell')
    t=T(seconds)
    y*=np.minimum(1,(seconds-t)/.59)[:,None]
    y=np.tanh(y*(3.2 if name=='court' else 1.7))
    y*=.747/max(float(np.max(np.abs(y))),.001)
    if path.exists():raise FileExistsError(path)
    with wave.open(str(path),'wb') as f:
        f.setparams((2,2,sr,0,'NONE','not compressed'));f.writeframes(np.rint(y*32767).astype('<i2').tobytes())

