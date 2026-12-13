"""Verify inventory with stdlib. Add --media for a fresh FFmpeg decode and timing checks."""
import argparse,hashlib,json,sys,subprocess as sp,csv
from pathlib import Path
from fractions import Fraction
root=Path(__file__).resolve().parent.parent

def require(ok,msg):
    if not ok:raise ValueError(msg)

def digest(file):
    h=hashlib.sha256()
    with file.open('rb') as src:
        for part in iter(lambda:src.read(1024*1024),b''):h.update(part)
    return h.hexdigest()

def check(media):
    entries=(root/'SHA256SUMS.txt').read_text(encoding='utf8').splitlines()
    require(len(entries)>50,'Incomplete inventory')
    for line in entries:
        code,name=line.split('  ',1)
        f=(root/name).resolve()
        require(f.is_relative_to(root) and f.is_file() and digest(f)==code,'Missing or changed: '+name)
    print('SHA-256 OK:',len(entries))
    if not media:return
    from engine.media_inspect import inspect
    from make import FILMS
    def run(*args):
        result=sp.run([sys.executable,'-B',*args],capture_output=True,cwd=root)
        if result.returncode:raise ValueError((result.stdout+result.stderr).decode('utf8','replace')[-1500:])
    def decode(file,width,height,fps,count):
        info,rc=inspect(root/file,True,300)
        require(not rc and info['decode_check']['status']=='passed',str(file))
        v,a=info['streams']
        require([v['codec_name'],v['pix_fmt'],a['codec_name']]==['h264','yuv420p','aac'],str(file))
        require([v['width'],v['height'],Fraction(v['avg_frame_rate']),int(v['nb_frames'])]==[width,height,fps,count],str(file))
        require(abs(float(a['duration'])-count/fps)<1/fps and int(a['sample_rate'])==48000,str(file))
        print(file,count,'frames, decode OK')
    for key,(name,title,w,h,fps,_,shots) in FILMS.items():
        d=Path(name);count=shots[-1][0]
        run('code/engine/project.py',d/'project.json')
        run('code/engine/check_timeline.py','--storyboard',d/'storyboard.csv','--audio-cues',d/'cues.csv','--end',str(count//fps))
        decode(d/'v01'/'final.mp4',w,h,fps,count)
        scan=json.loads((root/'qa'/(name+'.json')).read_text(encoding='utf8'))
        require(not scan['partial'] and scan['video']['frames']==count,name)
    decode('30s.mp4',1280,720,30,900)
    def rows(name):
        with (root/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
    levels=rows('04-pulse/levels.csv')
    require(len(levels)==288 and len(rows('04-pulse/bands.csv'))==1200,'Music table length')
    track=rows('05-court/trajectory.csv')
    require(len(track)==300 and float(track[213]['seconds'])==7.1,'Replay timing')
    require(abs(4.115-float(track[213]['x_m'])-.18)<.0001 and track[213]['status']=='simulated','Bounce')
    print('Timelines, audio data and replay OK')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--media',action='store_true')
    check(parser.parse_args().media)
