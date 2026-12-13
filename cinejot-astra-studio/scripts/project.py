#!/usr/bin/env python3
"""Validate, render or compare CineJot projects. Source paths are relative to the project directory."""
import argparse,csv,json,math,os,re,subprocess as sp,sys,tempfile
from pathlib import Path
from fractions import Fraction
from media_inspect import capabilities,inspect,INPUT_OPTIONS

def number(n,lo,hi,label):
    if type(n) not in (int,float) or not math.isfinite(n) or not lo<=n<=hi:
        raise ValueError(f'{label} 须在 {lo}–{hi} 范围内')
    return n
def stamp(t,ass=False):
    base=100 if ass else 1000
    # libass samples each frame at its PTS. Floor centiseconds to avoid delaying non-integer boundaries.
    s,f=divmod(math.floor(t*base) if ass else round(t*base),base)
    m,s=divmod(s,60);h,m=divmod(m,60)
    return f'{h}:{m:02}:{s:02}.{f:02}' if ass else f'{h:02}:{m:02}:{s:02}.{f:03}'
def load(file):
    if file.stat().st_size>4*1024**2:raise ValueError('工程配置过大')
    p=json.loads(file.read_text(encoding='utf-8-sig'))
    if not isinstance(p,dict) or p.get('schema')!=1:raise ValueError('需要 schema 1 工程')
    for key in ('burn','declick'):
        if key in p and type(p[key]) is not bool:raise ValueError(key+' 只接受布尔值')
    if type(p['schema'])!=int or not isinstance(p.get('assets'),dict):raise ValueError('需要 schema 1 和 assets 字典')
    if not isinstance(p.get('sfx',[]),list) or len(p.get('sfx',[]))>100:raise ValueError('音效用数组，最多 100 条')
    w,h=p['size'];fps=p['fps']
    if 'font' in p and (not isinstance(p['font'],str) or not re.fullmatch(r'[\w .-]{1,80}',p['font']) or not p['font'].strip()):
        raise ValueError('请使用有效的本地字体族名')
    if any(type(v)!=int or not 240<=v<=4096 or v%2 for v in (w,h)) or type(fps)!=int or fps not in (24,25,30,50,60):raise ValueError('检查分辨率或帧率')
    if not isinstance(p['shots'],list) or not p['shots']:raise ValueError('无镜头')
    if p.get('style') not in ['folio','atelier','grid','atlas','cinema','voice','tide']:raise ValueError('未知风格')
    assets={};base=file.resolve().parent
    for uid,name in p['assets'].items():
        if not isinstance(name,str) or not name or Path(name).anchor or '\\' in name or ':' in name or '..' in Path(name).parts:
            raise ValueError('只允许工程目录内的相对路径，用 / 分隔')
        f=(base/name).resolve()
        if not uid or not f.is_relative_to(base) or Path(name).is_absolute() or not f.is_file():raise ValueError('缺少工程内的相对路径素材 '+str(name))
        info,rc=inspect(f)
        if rc:raise ValueError(info.get('error','探测失败'))
        assets[uid]=info
    def check(k,typ,start,length):
        number(start,0,86400,'素材起点')
        info=assets[k]
        streams=info['stream_indices'][typ]
        if len(streams)!=1:raise ValueError(f'{k} 需要一条 {typ} 流，请先选择并拆出对应轨道')
        stream=next(s for s in info['streams'] if s['index']==streams[0])
        if typ=='video' and stream.get('color_transfer') in ('smpte2084','arib-std-b67'):raise ValueError('HDR 请先制作 SDR 代理或用支持 HDR 的工程')
        if abs(float(stream.get('start_time',0))-float(info['format'].get('start_time',0)))>.02:
            raise ValueError(f'{k} 的流起点与容器相差超过 20 ms，请先对齐')
        dur=float(stream.get('duration') or info['format'].get('duration',0))
        if start+length>dur+.002:raise ValueError(f'{k} 长度不足，需要 {start+length:.3f}s，现有 {dur:.3f}s')
    ids=set();n=0
    line_limit=int(w*.83/round(min(w,h)*(.068 if h>w else .055)))
    for shot in p['shots']:
        if not isinstance(shot['id'],str) or not re.fullmatch(r'[\w-]{1,64}',shot['id']) or shot['id'] in ids:raise ValueError('镜头 ID 为空或重复')
        ids.add(shot['id']);k=shot['frames']
        if type(k)!=int or k<1:raise ValueError('镜头帧数应为正整数')
        st=shot.get('in',0);check(shot['video'],'video',st,k/fps)
        if shot.get('audio'):check(shot['audio'],'audio',shot.get('audio_in',st),k/fps)
        if not isinstance(shot.get('caption',''),str) or len(shot.get('caption',''))>120:raise ValueError('字幕须为至多 120 字符的字符串')
        if len(' '.join(shot.get('caption','').split()))>line_limit*2:raise ValueError(f"{shot['id']} 字幕需拆分，当前最多两行")
        if not isinstance(shot.get('note',''),str):raise ValueError('批注须为文字')
        shot['_start']=n;n+=k
    if len(p['shots'])>100 or n/fps>300:raise ValueError('单次最多 100 镜、300 秒，长工程请分段')
    if p.get('music'):check(p['music'],'audio',0,n/fps)
    number(p.get('music_gain',.18),0,1,'配乐增益')
    for fx in p.get('sfx',[]):
        number(fx['at'],0,n/fps-.001,'音效起点')
        number(fx.get('gain',.45),0,1,'音效增益')
        check(fx['asset'],'audio',0,.001)
    return p,assets,n

def caption_files(p,out):
    W,H=p['size'];fps=p['fps']
    font=p.get('font','Microsoft YaHei' if os.name=='nt' else 'Heiti SC' if sys.platform=='darwin' else 'Noto Sans CJK SC')
    size=round(min(W,H)*(.068 if H>W else .055))
    margin=round(H*(.195 if H>W else .085))
    text=['[Script Info]','ScriptType: v4.00+',f'PlayResX: {W}',f'PlayResY: {H}','WrapStyle: 2','ScaledBorderAndShadow: yes','',
        '[V4+ Styles]','Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
        f'Style: Body,{font},{size},&H00F1FAFF,&H00FFFFFF,&H28100D08,&H72090704,-1,0,0,0,100,100,1,0,1,{size*.059:.2f},{size*.025:.2f},2,28,28,{margin},1',
        '', '[Events]','Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
    rows=[];cues=[]
    for sh in p['shots']:
        a=Fraction(sh['_start'],fps);b=a+Fraction(sh['frames'],fps)
        phrase=sh.get('caption','').strip()
        start=sh.get('audio_in',sh.get('in',0))
        rows.append([sh['id'],p.get('version','v01'),p['assets'][sh.get('audio') or sh['video']],stamp(start),stamp(start+b-a),stamp(a),stamp(b),'retain' if not sh.get('audio') or sh['audio']==sh['video'] else 'insert',phrase,p['assets'][sh['video']],sh.get('note',''),p.get('locked',''),'check export','planned'])
        if not phrase:continue
        safe=' '.join(phrase.split()).replace('{','（').replace('}','）').replace('\\','／')
        limit=int(W*.83/size)
        if len(safe)>limit*2:raise ValueError(f"{sh['id']} 字幕需拆分，当前最多两行")
        if len(safe)>limit:
            mid=(len(safe)+1)//2
            if safe[mid] in '，。！？、；':mid=min(mid+1,limit)
            safe=safe[:mid]+'\\N'+safe[mid:]
        text.append(f'Dialogue: 0,{stamp(a,True)},{stamp(b,True)},Body,,0,0,0,,{safe}')
        cues.append(f'{len(cues)+1}\n{stamp(a).replace(".",",")} --> {stamp(b).replace(".",",")}\n'+safe.replace('\\N','\n')+'\n')
    if cues:
        (out/'subtitles.ass').write_text('\n'.join(text)+'\n',encoding='utf-8-sig')
        (out/'subtitles.srt').write_text('\n'.join(cues),encoding='utf-8')
    with (out/'edit-decisions.csv').open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow('change_id,version,source_file,source_in,source_out,timeline_in,timeline_out,action,spoken_text,insert_asset,feedback,locked_items,verification,status'.split(','))
        for row in rows:w.writerow([("'"+str(v)) if str(v).startswith(('=','+','-','@')) else v for v in row])
    return bool(cues)

def verify_type(ff,out):
    # Exercise the same libass font provider as export. Keep the probe outside the deliverables.
    ass=(out/'subtitles.ass').read_text(encoding='utf-8-sig')
    header,actions=ass.split('Dialogue: ',1)
    words=''.join(line.split(',',9)[-1] for line in actions.splitlines())
    chars=''.join(dict.fromkeys(words.replace('\\N','')))
    sample=header+'Dialogue: 0,0:00:00.00,0:00:01.00,Body,,0,0,0,,'+chars+'\n'
    with tempfile.TemporaryDirectory(dir=out) as d:
        (Path(d)/'probe.ass').write_text(sample,encoding='utf-8-sig')
        r=sp.run([ff,'-hide_banner','-nostats','-f','rawvideo','-pix_fmt','rgb24','-video_size','640x360','-i','pipe:0','-vf','ass=probe.ass','-frames:v','1','-f','null','-'],input=bytes(640*360*3),cwd=d,capture_output=True,timeout=45)
        log=r.stderr.decode('utf-8','replace')
        if r.returncode:raise ValueError('ASS 字幕预检失败。'+log[-300:])
        if re.search(r'failed to find any fallback|failed to find font|fontselect: failed',log,re.I):
            raise ValueError('缺少字幕字形，请在工程中指定可读的 font 字体族或设 burn 为 false 并交付外挂字幕')
        families=[line.rsplit(',',1)[-1].strip() for line in log.splitlines() if 'fontselect:' in line and ' -> ' in line]
        return dict(sampled_characters=len(chars),fonts=[f for f in families if re.fullmatch(r'[\w .-]{1,96}',f)],missing_reported=False)

def render(p,assets,n,out):
    out=out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    subs=caption_files(p,out)
    W,H=p['size'];fps=p['fps'];ff=capabilities()['ffmpeg']
    if not ff:raise ValueError('找不到 FFmpeg')
    if subs and p.get('burn',True):
        result=verify_type(ff,out)
        (out/'font-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    cmd=[ff,'-v','error','-nostdin','-n','-xerror','-filter_complex_threads','3']
    filters=[];inputs=0;order=[]
    has_audio=any(s.get('audio') for s in p['shots'])
    def add(key,start,sec):
        nonlocal inputs
        cmd.extend(['-threads','1','-ss',f'{start:.9f}','-t',f'{sec+.08:.9f}',*INPUT_OPTIONS,'-i',assets[key]['file']])
        inputs+=1;return inputs-1
    for i,s in enumerate(p['shots']):
        d=s['frames']/fps;st=s.get('in',0)
        v=add(s['video'],st,d)
        stream=assets[s['video']]['stream_indices']['video'][0]
        vf=f'fps={fps},trim=end_frame={s["frames"]},setpts=N/({fps}*TB),scale=trunc(iw*sar/2)*2:ih,setsar=1,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},format=yuv420p'
        filters.append(f'[{v}:{stream}]{vf}[v{i}]');order.append(f'[v{i}]')
        if has_audio:
            if s.get('audio'):
                a=v if s['audio']==s['video'] and st==s.get('audio_in',st) else add(s['audio'],s.get('audio_in',st),d)
                src=f'[{a}:a:0]aresample=48000,aformat=channel_layouts=stereo,'
            else:src='anullsrc=r=48000:cl=stereo,'
            af=f'atrim=end_sample={round(d*48000)},asetpts=N/SR/TB'
            if p.get('declick',False):af+=f',afade=t=in:d=0.004,afade=t=out:st={max(0,d-.004):.7f}:d=0.004'
            filters.append(src+af+f'[a{i}]');order.append(f'[a{i}]')
    filters.append(''.join(order)+f'concat=n={len(p["shots"])}:v=1:a={int(has_audio)}[pic]'+('[dialog]' if has_audio else ''))
    picture='[pic]'
    if subs and p.get('burn',True):
        # Eliminate the sub-millisecond rounding drift accumulated by concat before libass samples a frame.
        filters.append(f'[pic]settb=1/1000,setpts=round(N*1000/{fps}),ass=subtitles.ass,settb=1/{fps},setpts=N[out]');picture='[out]'
    mix=['[dialog]'] if has_audio else []
    if p.get('music'):
        i=add(p['music'],0,n/fps)
        filters.append(f"[{i}:a:0]aresample=48000,atrim=end_sample={round(n*48000/fps)},volume={p.get('music_gain',.18)},afade=t=out:st={max(0,n/fps-.36)}:d=0.36[music]")
        mix.append('[music]')
    for j,fx in enumerate(p.get('sfx',[])):
        i=add(fx['asset'],0,n/fps-fx['at']);delay=round(fx['at']*1000)
        filters.append(f"[{i}:a:0]aresample=48000,adelay={delay}:all=1,volume={fx.get('gain',.45)}[fx{j}]")
        mix.append(f'[fx{j}]')
    if mix and not has_audio and not p.get('music'):
        filters.append(f'anullsrc=r=48000:cl=stereo,atrim=end_sample={round(n*48000/fps)}[silence]')
        mix.insert(0,'[silence]')
    if mix:
        filters.append(''.join(mix)+f'amix=inputs={len(mix)}:duration=longest:normalize=0,alimiter=limit=0.86:latency=1,atrim=end_sample={round(n*48000/fps)}[sound]')
    (out/'filters.txt').write_text(';\n'.join(filters),encoding='utf-8')
    cmd+=['-filter_complex_script','filters.txt','-map',picture]
    if mix:cmd+=['-map','[sound]','-c:a','aac','-b:a','192k','-ar','48000']
    cmd+=['-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-threads','4','-movflags','+faststart','rendering.mp4']
    r=sp.run(cmd,cwd=out,capture_output=True,timeout=1800)
    if r.returncode:raise ValueError(r.stderr.decode('utf-8','replace')[-1000:])
    tmp=out/'rendering.mp4';report,rc=inspect(tmp,True,300)
    if rc:raise ValueError('导出未完整解码，检查临时文件')
    video=report['streams'][0]
    if (video['width'],video['height'],int(video['nb_frames']),Fraction(video['avg_frame_rate']))!=(W,H,n,fps):
        raise ValueError('导出帧数或规格不符，请核对素材起点、长度和帧率')
    if mix and (not report['stream_indices']['audio'] or abs(float(report['streams'][1]['duration'])-n/fps)>.042):raise ValueError('实际音轨时长与画面不符')
    tmp.rename(out/'final.mp4')
    report['file']=report['format']['filename']='final.mp4'
    (out/'media.json').write_text(json.dumps(report,indent=2),encoding='utf-8')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('project',type=Path)
    p.add_argument('--render',type=Path,help='New output directory')
    p.add_argument('--compare',type=Path,help='Compare timeline and settings against earlier JSON')
    a=p.parse_args()
    try:
        cur,assets,count=load(a.project)
        data={'frames':count,'seconds':count/cur['fps'],'shots':len(cur['shots'])}
        if a.compare:
            prev,_,_=load(a.compare)
            old={c['id']:c for c in prev['shots']};new={c['id']:c for c in cur['shots']}
            data['changes']={k:[f for f in sorted(set(old.get(k,{}))|set(new.get(k,{}))) if old.get(k,{}).get(f)!=new.get(k,{}).get(f)] for k in sorted(set(old)|set(new)) if old.get(k)!=new.get(k)}
            data['settings']=[k for k in sorted(set(cur)|set(prev)) if k!='shots' and cur.get(k)!=prev.get(k)]
        if a.render:render(cur,assets,count,a.render);data['output']=str(a.render/'final.mp4')
        print(json.dumps(data,ensure_ascii=False,indent=2))
    except (KeyError,ValueError,TypeError,IndexError,AttributeError,ArithmeticError,RecursionError,OSError,sp.SubprocessError) as e:p.error('工程未完成，请核对素材和配置。'+str(e))
if __name__=='__main__':main()
