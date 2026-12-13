"""Thirty-second cut from the five finished films. Run after building the case folders."""
from draw import *
import argparse,subprocess as sp
from make import ROOT,FILMS,capabilities
from PIL import ImageOps
ff=capabilities()['ffmpeg']
# In point, duration, category, accent, audio gain.
mix=[(1.75,5,'微缩场景  /  BLENDER','#ffc49c',.90),
     (2.5,6.5,'角色动画  /  STORY','#ffd378',1),
     (1,6.5,'界面动效  /  PRODUCT','#be482d',.83),
     (4.75,5,'音乐可视化  /  SOUND','#83ede5',.97),
     (1.8,7,'模拟回放  /  SPORTS','#e0ff4e',1.19)]
levels=np.genfromtxt(ROOT/'04-pulse/levels.csv',delimiter=',',skip_header=1)
def title(a,i,x,y,fg,small):
    label=mix[i][2];accent=mix[i][3];name=list(FILMS.values())[i][1]
    a.text(x,y,'0'+str(i+1),37,accent,'it')
    a.line([(x+66,y),(x+103,y)],accent,2)
    a.text(x+124,y,label,21,small,'bold')
    a.text(x,y+74,name,66,fg,'song')
def composition(i,t,pic):
    if i==2:
        a=Art(1280,720,'#eae7d6',1)
        ink='#163c34';rust='#bb432f';f=mix[i][0]+t
        title(a,i,142,158,ink,ink)
        a.text(141,306,'收下一朵路边的花。',32,ink,'song')
        a.line([(146,381),(516,381)],'#abb4a3',1)
        for j,(word,st,en) in enumerate([('打开花笺',1,3.92),('点亮收藏',3.92,5.64),('查看花笺集',5.64,8)]):
            c=rust if st<=f<en else '#657269'
            y=442+j*56
            a.oval(161,y,8,8,c if c==rust else None,c,2)
            a.text(203,y,word,25,c,'bold')
        a.box(690,29,383,677,'#cfcebe',31)
        a.box(675,14,392,692,ink,34)
        im=pic.resize((378,672),Image.Resampling.LANCZOS)
        mask=Image.new('L',im.size);ImageDraw.Draw(mask).rounded_rectangle((0,0,377,671),26,fill=255)
        a.im.paste(im,(682,24),mask)
        return a.end()
    if i==3:
        a=Art(1280,720,'#030409',1);fg='#f7f3ea'
        a.im.paste(pic.resize((720,720),Image.Resampling.LANCZOS),(520,0))
        title(a,i,102,181,fg,fg)
        a.text(105,350,'三段频率，一朵声音的花。',27,fg,'song')
        f=round(24*(t+mix[i][0]))
        for j,(lab,clr) in enumerate(zip(['LOW','MID','HIGH'],['#83ede5','#ff9978','#dd93f9'])):
            a.text(106,442+54*j,lab,19,clr,'mono')
            a.box(202,438+54*j,254,6,'#1c2732',2)
            a.box(202,438+54*j,254*min(levels[f,j+2]/1.2,1),6,clr,2)
        return a.end()
    # Temporary lower third. Keep the tennis replay's corner indicators visible.
    live=1-ease(t,1.04,1.54)
    if live<.001:return pic
    a=Art(1280,720,'#071517',1)
    a.im.paste(pic)
    if i==4:
        a.box(0,366,413,139,'#102a29')
        a.text(46,402,'05     /     模拟回放   SPORTS',21,'#e0ff4e','bold')
        a.text(43,462,'边线以内',53,'#fff8ee','song')
    else:
        ramp=Image.fromarray(np.clip((np.linspace(0,1,720)[:,None]-.47)*1.85*(1-np.linspace(0,1,1280)[None,:]**.7)*255,0,242).astype('uint8'))
        a.im.paste((0,14,21),(0,0,1280,720),ramp)
        title(a,i,62,538,'#fffdf5','#fffdf5')
    return Image.blend(pic,a.im,live)
def build():
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument('output',type=Path)
    a=cli.parse_args()
    if a.output.exists():cli.error('Use a new output name')
    paths=[ROOT/c[0]/'v01/final.mp4' for c in FILMS.values()]
    base=[ff,'-nostdin','-v','error','-n']
    cmd=base+['-f','rawvideo','-pixel_format','rgb24','-video_size','1280x720','-framerate','30','-i','pipe:0']
    parts=[]
    for i,(src,(s,d,_,_,gain)) in enumerate(zip(paths,mix)):
        cmd.extend(['-ss',str(s),'-t',str(d),'-i',str(src)])
        parts.append(f'[{i+1}:a]asetpts=PTS-STARTPTS,aresample=48000,apad,atrim=end_sample={int(d*48000)},volume={gain},afade=t=in:d=.07,afade=t=out:st={d-.15}:d=.15[a{i}]'.replace('d=.','d=0.'))
    parts.append('[a0][a1][a2][a3][a4]concat=n=5:v=0:a=1[a]')
    cmd+=['-filter_complex',';'.join(parts),'-map','0:v','-map','[a]','-threads','4',
          '-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',str(a.output)]
    with sp.Popen(cmd,stdin=sp.PIPE) as enc:
        for i,(path,(s,d,*_)) in enumerate(zip(paths,mix)):
            w,h=list(FILMS.values())[i][2:4]
            with sp.Popen(base+['-ss',str(s),'-i',str(path),'-vf','fps=30','-frames:v',str(int(d*30)),
                       '-an','-f','rawvideo','-pix_fmt','rgb24','pipe:1'],stdout=sp.PIPE) as dec:
                for j in range(round(d*30)):
                    im=Image.frombytes('RGB',(w,h),dec.stdout.read(w*h*3))
                    enc.stdin.write(composition(i,j/30,im).tobytes())
                if dec.wait():raise RuntimeError('Decode failed')
        enc.stdin.close()
        if enc.wait():raise RuntimeError('Encode failed')
if __name__=='__main__':build()
