#!/usr/bin/env python3
"""Timestamped visual and audio evidence. No inferred story, speaker, instrument or camera labels."""
from pathlib import Path
import sys, json, argparse, csv, subprocess as sp, re
from media_inspect import inspect, capabilities, INPUT_OPTIONS
from review_scan import frames, detect
def vision(a,info,ff):
    import numpy as np
    if not info['stream_indices']['video']:return None
    pics,times,more=frames(a,info,info['stream_indices']['video'][0],ff)
    marks=detect(pics,times,6)
    cuts=[0]+[m['index'] for m in marks if m['kind']=='cut']+[len(pics)]
    shots=[]
    for start,end in zip(cuts,cuts[1:]):
        # Use normalized coordinates. Dominant regions are not subject detections.
        s=pics[start:end]
        at=(start+end-1)//2
        ref=pics[at].astype(np.float32)
        lum=ref@np.array([.2126,.7152,.0722])
        energy=np.hypot(*np.gradient(lum)); yy,xx=np.indices(lum.shape)
        ctr=None if energy.sum()<1 else [round(float((q*energy).sum()/energy.sum()/v),3) for q,v in ((xx,95),(yy,53))]
        rgb=ref.astype(int)//32
        palette=[]
        idx=np.argsort(-np.bincount((rgb[:,:,0]*64+rgb[:,:,1]*8+rgb[:,:,2]).flatten()))
        for c in idx[:5]:
            colors=ref[(rgb[:,:,0]*64+rgb[:,:,1]*8+rgb[:,:,2])==c]
            if len(colors):palette.append('#%02x%02x%02x'%tuple(colors.mean(0).astype(int)))
        changes=[]
        for j in range(0,len(s)-1,128):
            changes.extend(np.abs(np.diff(s[j:j+129].astype('float32'),axis=0)).mean(axis=(1,2,3)))
        speed=float(np.median(changes)) if len(changes) else None
        shots.append(dict(id=f'S{len(shots)+1:02}',start_s=times[start]/1e6,
            next_cut_s=times[end]/1e6 if end<len(pics) else None,last_frame_s=times[end-1]/1e6,representative_s=times[at]/1e6,
            median_change=speed,activity_hint=('near-static' if speed<.7 else 'low' if speed<4 else 'high') if speed is not None else None,
            edge_center_xy=ctr,mean_luma=round(float(lum.mean()),1),palette=palette))
    return dict(shots=shots,candidates=marks,frames=len(pics),partial=more,
                note='96x54 sampled colors and edge energy. Not subject, lens or camera-motion classifications. Last frame is inclusive.')
def sound(a,info,ff):
    import numpy as np
    if not info['stream_indices']['audio']:return None
    cmd=[sys.executable,'-B',str(Path(__file__).with_name('audio_map.py')),info['file'],'--seconds',str(a.seconds),'--window-ms','20']
    r=sp.run(cmd,capture_output=True,timeout=a.timeout)
    if r.returncode:raise ValueError(r.stderr.decode('utf-8','replace')[-300:])
    rows=list(csv.DictReader(r.stdout.decode('utf-8').splitlines()))
    if not rows:raise ValueError('音频无可分析的样本')
    data=np.array([[float(row[k]) for k in ['rms_linear','low_power','mid_power','high_power']] for row in rows])
    if not np.isfinite(data).all():raise ValueError('音频测量出现非有限值')
    env=data[:,0];edges=np.maximum(0,np.diff(np.sqrt(env),prepend=0))
    thr=max(.018,float(np.quantile(edges,.90))*1.15)
    ons=[]
    for i in np.argsort(-edges):
        if edges[i]<thr:break
        if all(abs(i-k)>5 for k in ons):ons.append(int(i))
    ons.sort()
    bpm=None
    if len(ons)>=6 and len(env)>=200:
        x=edges-edges.mean()
        energy=max(1e-9,float(np.sum(x*x)))
        corr=[float(np.sum(x[n:]*x[:-n]))/energy for n in range(16,51)]
        if max(corr)>.28:bpm=round(3000/(16+int(np.argmax(corr))),1)
    regions=[]
    for i in range(0,len(rows),100):
        d=data[i:i+100].mean(axis=0)
        regions.append(dict(start_s=i*.02,rms=round(float(d[0]),5),
            main_band=['low','mid','high'][int(np.argmax(d[1:]))] if d[0]>.001 else 'quiet'))
    result=sp.run([ff,'-nostdin','-nostats','-hide_banner',*INPUT_OPTIONS,'-i',info['file'],'-t',str(a.seconds),
        '-map',f"0:{info['stream_indices']['audio'][0]}",'-af','loudnorm=print_format=json','-f','null','-'],
        capture_output=True,timeout=a.timeout)
    m=re.search(rb'\{\s*"input_i".*?\}',result.stderr,re.S)
    measured=json.loads(m.group(0)) if m and not result.returncode else {}
    return dict(analyzed_s=sum(int(r['samples_per_channel']) for r in rows)/24000,
        onsets_ms=[i*20 for i in ons],bpm_candidate=bpm,windows=regions,
        integrated_lufs=measured.get('input_i'),true_peak_dbtp=measured.get('input_tp'),
        note='20 ms windows. Check transients, octave ambiguity and phrasing by ear. Null loudness means measurement unavailable.')
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path);p.add_argument('--mode',choices=['video','audio','both'],default='both')
    p.add_argument('--limit',type=int,default=3000);p.add_argument('--seconds',type=int,default=60)
    a=p.parse_args();a.timeout=180;a.start=0;a.end=a.seconds
    if not 1<=a.limit<=6000 or not 1<=a.seconds<=300:p.error('limit 1–6000, seconds 1–300')
    info,rc=inspect(a.input);ff=capabilities()['ffmpeg']
    if rc or not ff:p.error(info.get('error','FFmpeg unavailable'))
    try:
        video=vision(a,info,ff) if a.mode!='audio' else None
        audio=sound(a,info,ff) if a.mode!='video' else None
        if video is None and audio is None:p.error('缺少对应媒体流')
        partial=bool(video and video['partial']) or float(info['format'].get('duration',0))>a.seconds+.01
        print(json.dumps(dict(file=a.input.name,partial=partial,video=video,audio=audio),indent=2,ensure_ascii=False))
        return 6 if partial else 0
    except (ImportError,ValueError,KeyError,OSError,sp.SubprocessError) as e:p.error(str(e))
if __name__=='__main__':sys.exit(main())
