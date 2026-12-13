#!/usr/bin/env python3
"""Track a distinctive, nearly rigid patch. A manual anchor also resets identity after a cut."""
import argparse,csv,json,math,subprocess,sys
from pathlib import Path
from media_inspect import inspect,capabilities,INPUT_OPTIONS

def track(src,anchors,cuts,threshold,target,radius):
    import cv2,numpy as np
    tools=capabilities()
    info,code=inspect(src)
    if code or len(info['stream_indices']['video'])!=1 or not tools['ffmpeg']:
        raise ValueError('需要 FFmpeg、FFprobe 和单视频流')
    idx=info['stream_indices']['video'][0]
    v=next(s for s in info['streams'] if s['index']==idx)
    W,H=v['width'],v['height']
    if any(r.get('rotation') for r in v.get('side_data_list',[])) or v.get('sample_aspect_ratio') not in (None,'0:1','1:1'):
        raise ValueError('先制作正向方形像素代理，再重新确定坐标')
    probe=subprocess.run([tools['ffprobe'],'-v','error',*INPUT_OPTIONS,'-select_streams',str(idx),
        '-show_entries','frame=best_effort_timestamp_time','-of','json',info['file']],capture_output=True,check=True,timeout=150)
    times=[float(r['best_effort_timestamp_time']) for r in json.loads(probe.stdout)['frames']]
    if not times or any(t2<=t1 for t1,t2 in zip(times,times[1:])) or min(anchors)<0 or max(anchors)>=len(times) or any(c<0 or c>=len(times) for c in cuts):
        raise ValueError('请检查锚点、切镜和原始时间戳')
    boxes={}
    for i,(x,y,w,h) in anchors.items():
        if min(x,y)<0 or min(w,h)<8 or x+w>W or y+h>H:raise ValueError('锚框越界或小于 8 像素')
        boxes[i]=(x,y,w,h)
    command=[tools['ffmpeg'],'-v','error','-nostdin','-xerror',*INPUT_OPTIONS,'-i',info['file'],
             '-map',f'0:{idx}','-fps_mode','passthrough','-pix_fmt','bgr24','-f','rawvideo','pipe:1']
    ref=None;miss=0
    with subprocess.Popen(command,stdout=subprocess.PIPE) as proc:
        for i,pts in enumerate(times):
            frame=np.frombuffer(proc.stdout.read(W*H*3),np.uint8).reshape((H,W,3))
            if i in cuts:ref=None
            score='';state='lost';out=['']*4
            if i in boxes:
                x,y,w,h=boxes[i];ref=frame[y:y+h,x:x+w].copy()
                if np.max(np.std(ref,axis=(0,1)))<4:raise ValueError('锚框缺少纹理，请包含目标边缘或清晰标志')
                state='manual';out=[x,y,w,h];miss=0;vx=vy=0
            elif ref is not None:
                # Correlation is a matching score, not a calibrated probability.
                R=int(max(w,h)*radius);px=round(x+vx);py=round(y+vy)
                x0=max(0,min(px-R,W-w));y0=max(0,min(py-R,H-h))
                sub=frame[y0:max(y0+h,py+h+R),x0:max(x0+w,px+w+R)]
                m=cv2.matchTemplate(sub,ref,cv2.TM_CCOEFF_NORMED)
                _,conf,_,(u,v)=cv2.minMaxLoc(m)
                m[max(0,v-h//2):v+h//2+1,max(0,u-w//2):u+w//2+1]=-2
                margin=conf-float(m.max());score=f'corr={conf:.4f} margin={margin:.4f}'
                if conf>=threshold and margin>=.042:
                    dx,dy=x0+u-x,y0+v-y
                    vx,vy=dx/(miss+1),dy/(miss+1)
                    x,y=x0+u,y0+v;miss=0;out=[x,y,w,h];state='tracked'
                else:
                    miss+=1
                    if miss>12:ref=None
            yield [target,i,f'{pts:.7f}',*out,'pixel','',state,'anchor' if state=='manual' else 'template',score]
        if proc.stdout.read(1):raise ValueError('实际帧数与时间戳不一致')
    if proc.returncode:raise ValueError('视频未完整解码')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--anchor',action='append',required=True,help='frame,x,y,width,height; repeat as needed')
    p.add_argument('--id',default='A');p.add_argument('--cuts',default='')
    p.add_argument('--threshold',type=float,default=.90);p.add_argument('--radius',type=float,default=1.5)
    a=p.parse_args()
    try:
        if not .5<=a.threshold<=1 or not .25<=a.radius<=4 or not a.id.strip():raise ValueError('检查 ID、阈值和搜索半径')
        anchors={}
        for line in a.anchor:
            frame,x,y,w,h=map(int,line.split(','))
            if frame in anchors:raise ValueError('锚点帧重复')
            anchors[frame]=(x,y,w,h)
        rows=list(track(a.source,anchors,set(int(n) for n in a.cuts.split(',') if n),a.threshold,a.id,a.radius))
        with a.output.open('x',encoding='utf-8',newline='') as file:
            writer=csv.writer(file)
            writer.writerow('object_id,frame_index,pts_seconds,x,y,width,height,coordinate_space,confidence,status,method,notes'.split(','))
            writer.writerows(rows)
        print(json.dumps({status:sum(r[9]==status for r in rows) for status in ('manual','tracked','lost')}))
    except (ValueError,OSError,KeyError,ImportError,subprocess.SubprocessError) as e:p.error(str(e))
if __name__=='__main__':main()
