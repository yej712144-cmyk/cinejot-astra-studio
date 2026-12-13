"""Small deterministic drawing primitives for the four animated studies."""
from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageColor,ImageFilter
from math import sin,cos,sqrt,pi,exp,atan2,log
import numpy as np
import os
def clamp(x):return min(1.,max(0.,x))
def ease(t,a=0,b=1):
    x=clamp((t-a)/(b-a));return x*x*(3-2*x)
def lerp(a,b,t):return a+(b-a)*t
def blend(a,b,t):
    return tuple(round(lerp(i,j,clamp(t))) for i,j in zip(rgb(a),rgb(b)))
def rgb(c):return ImageColor.getrgb(c) if isinstance(c,str) else c
def bz(a,b,c,d,steps=30):
    def interp(x,y,z,w,u):return (1-u)**3*x+3*(1-u)**2*u*y+3*(1-u)*u*u*z+u**3*w
    return [tuple(interp(a[k],b[k],c[k],d[k],j/steps) for k in (0,1)) for j in range(steps+1)]
def grad(w,h,a,b):
    arr=np.linspace(rgb(a),rgb(b),h).reshape((h,1,3)).astype('uint8')
    return Image.fromarray(arr).resize((w,h))
@lru_cache(maxsize=256)
def font(key,n):
    table={
    'song':[('Supplemental/Songti.ttc',1),'simsun.ttc','NotoSerifCJK-Regular.ttc'],
    'zh':['STHeiti Light.ttc','msyh.ttc','NotoSansCJK-Regular.ttc'],
    'bold':['STHeiti Medium.ttc','msyhbd.ttc','NotoSansCJK-Bold.ttc'],
    'serif':['Supplemental/Georgia.ttf','georgia.ttf','DejaVuSerif.ttf'],
    'it':['Supplemental/Georgia Italic.ttf','georgiai.ttf','DejaVuSerif-Italic.ttf'],
    'sans':['Supplemental/Arial.ttf','arial.ttf','DejaVuSans.ttf'],
    'black':['Supplemental/Arial Bold.ttf','arialbd.ttf','DejaVuSans-Bold.ttf'],
    'num':['Supplemental/DIN Alternate Bold.ttf','arialbd.ttf','DejaVuSans-Bold.ttf'],
    'mono':['Menlo.ttc','consola.ttf','DejaVuSansMono.ttf']}
    mac,win,linux=table[key]
    file,idx=mac if isinstance(mac,tuple) else (mac,0)
    for f,i in [(os.getenv('CJ_FONT_'+key.upper()),0),('/System/Library/Fonts/'+file,idx),('C:/Windows/Fonts/'+win,0),('/usr/share/fonts/opentype/noto/'+linux,0),(linux,0)]:
        if f:
            try:return ImageFont.truetype(f,n,index=i)
            except OSError:pass
    raise RuntimeError('Set CJ_FONT_'+key.upper()+' to a font file before rendering.')
class Art:
    def __init__(self,w,h,bg,s=2):
        self.w,self.h,self.s=w,h,s;self.z=1;self.ox=self.oy=0
        self.im=bg.copy() if isinstance(bg,Image.Image) else Image.new('RGB',(w*s,h*s),bg)
        self.d=ImageDraw.Draw(self.im)
    def camera(self,zoom=1,focus=None,at=None):
        self.z=zoom
        x,y=focus or (self.w/2,self.h/2);X,Y=at or (self.w/2,self.h/2)
        self.ox=X-x*self.z;self.oy=Y-y*self.z
    def xy(self,x,y):return round((x*self.z+self.ox)*self.s),round((y*self.z+self.oy)*self.s)
    def n(self,u):return max(1,round(u*self.s*self.z))
    def poly(self,ps,c):self.d.polygon([self.xy(*p) for p in ps],fill=c)
    def line(self,ps,c,w=1):self.d.line([self.xy(*p) for p in ps],fill=c,width=self.n(w),joint='curve')
    def box(self,x,y,w,h,c,r=0,edge=None,sw=1):
        if min(w,h)<=0:return
        p=[self.xy(x,y),self.xy(x+w,y+h)]
        if r:self.d.rounded_rectangle(p,radius=self.n(min(r,w/2,h/2)),fill=c,outline=edge,width=self.n(sw))
        else:self.d.rectangle(p,fill=c,outline=edge,width=self.n(sw))
    def oval(self,x,y,rx,ry,c,edge=None,sw=1):
        if rx<=0 or ry<=0:return
        self.d.ellipse([self.xy(x-rx,y-ry),self.xy(x+rx,y+ry)],fill=c,outline=edge,width=self.n(sw))
    def dot(self,x,y,r,c):self.oval(x,y,r,r,c)
    def text(self,x,y,s,size,c,kind='zh',a='lm',limit=None):
        px=self.n(size);f=font(kind,px)
        if limit and f.getlength(s)>self.n(limit):
            f=font(kind,max(1,int(px*self.n(limit)/f.getlength(s))))
        self.d.text(self.xy(x,y),s,font=f,fill=c,anchor=a)
    def end(self):
        return self.im if self.s==1 else self.im.resize((self.w,self.h),Image.Resampling.LANCZOS)

