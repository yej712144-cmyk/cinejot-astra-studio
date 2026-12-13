"""Rebuild an individual study. Leaves the supplied exports intact."""
import argparse,importlib,json,subprocess as sp,sys,shutil
from pathlib import Path
from engine.media_inspect import capabilities

ROOT=Path(__file__).resolve().parent.parent
# Folder, title, width, height, frames/second, look, out frames and timing notes.
FILMS={
'bay':('01-bay','海湾七号站',1280,720,24,'cinema',[
 (84,'沿海面接近站台，到站铃的双音引出列车'),(162,'跟车横移，站房向后掠过'),(240,'向上拉开，找回海岸线')]),
'flight':('02-flight','接住一颗星',1280,720,24,'atelier',[
 (44,'屋顶的小猫发现流星'),(88,'沿弧线落到掌心'),(166,'特写，眼睛跟着星星移动'),(213,'蓄力再送它回到天空'),(288,'光在村庄里亮起来')]),
'note':('03-note','野签',720,1280,30,'folio',[
 (46,'浏览花笺'),(118,'打开花笺，插图连续放大'),(169,'收藏并反馈'),(193,'回到列表，切换收藏'),(270,'新花笺进入收藏夹')]),
'pulse':('04-pulse','相位花园',960,960,24,'tide',[
 (96,'低频推动粒子环'),(192,'中频展开流线'),(288,'高频点亮外缘')]),
'court':('05-court','边线以内',1280,720,30,'grid',[
 (26,'显示模拟球场与击球点'),(86,'球飞越网，触地'),(128,'停留在落点'),(213,'放大并放慢最后一段飞行'),(300,'显示球心至边线的模拟距离')])}
PROOFS={'flight':[.55,2.98,4.52,6.2,7.78,10.75],'note':[.75,2.4,4.27,5.18,6.8,8.55],
'pulse':[.53,2.7,4.51,6.72,9.04,11.5],'court':[.8,1.89,3.3,5.3,7.18,9.3]}

def build():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('name',choices=FILMS)
    cli.add_argument('--out',type=Path,required=True,help='Fresh output directory')
    cli.add_argument('--frames',type=Path,help='bay only: folder of B_0001.png ... B_0240.png')
    cli.add_argument('--music',type=Path,help='pulse only: local WAV, at least 12 s')
    cli.add_argument('--proof',action='store_true',help='Draw six stills instead of a movie (2D studies only)')
    cli.add_argument('--synth',action='store_true',help='Generate the score again from code/scores.py')
    a=cli.parse_args()
    name=a.name
    if a.frames and name!='bay' or a.proof and name=='bay' or a.music and (name!='pulse' or a.synth):
        cli.error('Check --frames, --music, --synth and --proof for this film')
    folder,title,w,h,fps,look,cuts=FILMS[name]
    template=ROOT/folder
    frames=cuts[-1][0]
    ff=capabilities().get('ffmpeg')
    if not ff:cli.error('FFmpeg unavailable')
    out=a.out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    plate=out/'picture.mp4'
    score=out/'score.wav'
    if a.synth:
        from scores import make
        make(name,frames/fps,score)
    else:
        src=a.music if a.music else template/'score.wav'
        if src.suffix.lower()!='.wav' or not src.is_file():cli.error('Local WAV required')
        shutil.copyfile(src,score)
    pre=[ff,'-nostdin','-v','error','-n']
    enc=['-an','-c:v','libx264','-threads','4','-pix_fmt','yuv420p','-crf','16','-movflags','+faststart',str(plate)]
    if name=='bay':
        if a.frames:
            sp.run(pre+['-framerate',str(fps),'-start_number','1','-i',str(a.frames/'B_%04d.png'),'-frames:v',str(frames)]+enc,check=True)
        else:shutil.copyfile(template/'picture.mp4',plate)
    else:
        mod=importlib.import_module(name)
        if hasattr(mod,'prepare'):mod.prepare(out,fps,frames)
        if a.proof:
            from PIL import Image
            pw=437 if w>h else (322 if w==h else 219)
            ph=round(h*pw/w)
            cols=6 if w<h else 3
            im=Image.new('RGB',(pw*cols,ph*(6//cols)))
            for j,t in enumerate(PROOFS[name]):
                im.paste(mod.frame(t).resize((pw,ph),Image.Resampling.LANCZOS),(j%cols*pw,j//cols*ph))
            im.save(out/'proof.jpg',quality=91)
            return
        cmd=pre+['-f','rawvideo','-pixel_format','rgb24','-video_size',f'{w}x{h}','-framerate',str(fps),'-i','pipe:0']+enc
        with sp.Popen(cmd,stdin=sp.PIPE) as p:
            for i in range(frames):
                im=mod.frame(i/fps)
                if im.size!=(w,h) or im.mode!='RGB':raise ValueError('Incorrect canvas')
                p.stdin.write(im.tobytes())
            p.stdin.close()
            if p.wait():raise RuntimeError('FFmpeg failed')
    shots=[];st=0
    for i,(end,note) in enumerate(cuts,1):
        shots.append({'id':'S%02d'%i,'video':'visual','frames':end-st,'in':st/fps,'note':note})
        st=end
    project=dict(schema=1,name=title,version='v01',style=look,fps=fps,size=[w,h],
                 assets={'visual':'picture.mp4','sound':'score.wav'},music='sound',music_gain=.714 if name=='pulse' else .83,shots=shots)
    from timings import write_timing
    write_timing(name,out,project,custom_music=bool(a.music))
    (out/'project.json').write_text(json.dumps(project,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    sp.run([sys.executable,'-B',str(ROOT/'code/engine/project.py'),'project.json','--render','v01'],check=True,cwd=out)

if __name__=='__main__':build()
