#!/usr/bin/env python3
"""Generate a reversible draft from timed subtitles or an existing local faster-whisper model folder."""
import argparse,json,math,re,sys
from pathlib import Path
from media_inspect import inspect

def readtime(value):
    parts=value.replace(',','.').split(':')
    if len(parts)==2:parts=['0']+parts
    h,m,s=parts
    if not 0<=int(m)<60 or not 0<=float(s)<60 or int(h)<0:raise ValueError('时间码超出范围')
    return int(h)*3600+int(m)*60+float(s)
def subtitles(path):
    s=path.read_text(encoding='utf-8-sig')
    for block in re.split(r'\n[ \t]*\n',s.strip()):
        lines=block.splitlines()
        where=next((i for i,x in enumerate(lines) if '-->' in x),None)
        if where is None:
            if block.lstrip().startswith(('WEBVTT','NOTE','STYLE','REGION')):continue
            raise ValueError('字幕缺少时间范围')
        a,b=lines[where].split('-->')
        phrase=re.sub('<[^>]*>','',' '.join(lines[where+1:])).strip()
        yield readtime(a.strip()),readtime(b.strip().split()[0]),phrase
def speech(file,model):
    if not model.is_dir():raise ValueError('需要已安装的本地模型目录。本工具不自动下载')
    import os
    os.environ['HF_HUB_OFFLINE']='1'
    from faster_whisper import WhisperModel
    inst=WhisperModel(str(model.resolve()),device='cpu',compute_type='int8',local_files_only=True)
    segs,_=inst.transcribe(str(file),language='zh',vad_filter=True)
    for item in segs:yield item.start,item.end,item.text.strip()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path);p.add_argument('output',type=Path)
    opts=p.add_mutually_exclusive_group(required=True)
    opts.add_argument('--captions',type=Path);opts.add_argument('--local-model',type=Path)
    p.add_argument('--visual',type=Path,help='If source is audio only, specify a same-duration visual track')
    p.add_argument('--drop',default='',help='Comma separated ONE-based cue IDs, explicit editorial removals only')
    p.add_argument('--handles',type=float,default=.12,help='Maximum adjoining silence kept at either end')
    p.add_argument('--fps',type=int,choices=[24,25,30,50,60],default=30)
    p.add_argument('--size',nargs=2,type=int,default=[1080,1920])
    a=p.parse_args()
    try:
        src=a.source.resolve();base=a.output.resolve().parent
        if a.output.suffix.lower()!='.json':raise ValueError('输出应为 JSON 工程')
        if any(v%2 or not 240<=v<=4096 for v in a.size):raise ValueError('宽高请用 240–4096 的偶数')
        if not src.is_relative_to(base) or (a.visual and not a.visual.resolve().is_relative_to(base)):
            raise ValueError('请将工程 JSON 放在素材所在的目录或共同父目录')
        if a.output.exists() or not 0<=a.handles<=3:raise ValueError('输出文件已存在或预留时长越界')
        info,code=inspect(src)
        if code or len(info['stream_indices']['audio'])!=1:raise ValueError('需要一条可读音轨')
        if not info['stream_indices']['video'] and not a.visual:raise ValueError('纯音频请输入配套 --visual 视频')
        total=float(info['format']['duration'])
        if a.visual:
            picture,rc=inspect(a.visual)
            if rc or len(picture['stream_indices']['video'])!=1 or float(picture['format']['duration'])+.002<total:
                raise ValueError('需要覆盖原时长、含一条视频流的画面')
        elif len(info['stream_indices']['video'])!=1:raise ValueError('需要先选择单一视频流')
        lines=list(subtitles(a.captions) if a.captions else speech(src,a.local_model))
        if not lines:raise ValueError('没有可用字幕')
        last=0;fps=a.fps
        for st,end,phrase in lines:
            if not last<=st<end<=total+.002 or not phrase:raise ValueError('字幕倒序、重叠、空白或越界')
            last=end
        drop={int(n) for n in a.drop.split(',') if n}
        if any(n<1 or n>len(lines) for n in drop):raise ValueError('删除段号不存在')
        shots=[]
        for i,(st,end,phrase) in enumerate(lines):
            if i+1 in drop:continue
            left=max(st-a.handles,(lines[i-1][1]+st)*.5 if i else 0)
            right=min(end+a.handles,(lines[i+1][0]+end)*.5 if i+1<len(lines) else total)
            start_frame=round(left*fps);stop=min(round(right*fps),math.floor((total+.001)*fps))
            if stop<=start_frame:raise ValueError('片段过短，核对分句')
            shots.append(dict(id=f'Q{i+1:03}',video='visual' if a.visual else 'main',
                audio='main',frames=stop-start_frame,caption=phrase,note='核对气口、否定和专名',**{'in':start_frame/fps}))
        if not shots:raise ValueError('未保留任何字幕')
        if len(shots)>100 or sum(s['frames'] for s in shots)>300*fps:raise ValueError('请拆分工程，单次最多 100 镜、300 秒')
        assets={'main':src.relative_to(base).as_posix()}
        if a.visual:assets['visual']=a.visual.resolve().relative_to(base).as_posix()
        result=dict(schema=1,name=src.stem,version='v01',style='voice',fps=fps,size=a.size,assets=assets,
                    shots=shots,declick=True,burn=True,dropped=sorted(drop),transcript='imported' if a.captions else 'machine-draft')
        with a.output.open('x',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
        print(json.dumps(dict(shots=len(shots),frames=sum(s['frames'] for s in shots),dropped=sorted(drop),note='Draft. Check retained speech and breath boundaries.')))
    except (ValueError,KeyError,IndexError,RuntimeError,ImportError,OSError) as e:p.error(str(e))
if __name__=='__main__':main()
