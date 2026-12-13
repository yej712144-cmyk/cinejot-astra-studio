"""Check the public downloads. Use --build to refresh the offline starter and its checksums."""
import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'downloads'
SKILL = ROOT / 'cinejot-astra-studio'
FILMS = ROOT / 'CineJot-Examples-Vol02'
VERSION = re.search(r'(?m)^  version: "([\w.-]+)"$', (SKILL/'SKILL.md').read_text(encoding='utf8'))[1]
BUNDLE = DIST / f'CineJot-Start-v{VERSION}.zip'
PACKAGE = DIST / f'CineJot-Astra-Studio-v{VERSION}.zip'
STUDIO = DIST / f'CineJot-Motion-Studio-v{VERSION}.html'
SUMS = DIST / 'SHA256SUMS.txt'
REEL = FILMS/'30s.mp4'
BASE = 'CineJot-Start/'
EXTRA = [ROOT/'index.html', ROOT/'start/studio.js', ROOT/'start/studio.css', FILMS/'stills/reel.jpg']


def require(test, message):
    if not test:
        raise ValueError(message)


def rel(file):
    return file.relative_to(ROOT).as_posix()


def checksum_list():
    return ''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n'
                   for p in (PACKAGE, STUDIO, BUNDLE))


def validate_skill():
    # Use the reviewed install archive as the allowlist. Never include arbitrary workspace files.
    with ZipFile(PACKAGE) as archive:
        names = archive.namelist()
        require(len(names)==len(set(names)), 'Duplicate skill files')
        for name in names:
            f=ROOT/name
            require(f.resolve().is_relative_to(SKILL) and f.is_file(), 'Invalid path '+name)
            require(archive.read(name)==f.read_bytes(), 'Install archive is out of date: '+name)
        require('cinejot-astra-studio/SKILL.md' in names, 'Missing skill')
    checks = [sys.executable,'-B','scripts/check_timeline.py','--storyboard','examples/storyboard.csv',
              '--audio-cues','examples/audio-cues.csv','--end','6']
    result=json.loads(subprocess.check_output(checks,cwd=SKILL))
    require(result['status']=='ok' and [x['rows'] for x in result['checks']]==[3,2], 'Starter timeline')
    return [ROOT/name for name in sorted(names)]


def validate_bundle(bundle, members):
    with ZipFile(bundle) as archive:
        required = {BASE+rel(f) for f in members+[REEL]}
        require(required==set(archive.namelist()) and len(required)==len(archive.namelist()), 'Unexpected ZIP contents')
        require(archive.testzip() is None, 'Bad ZIP checksum')
        for src in members:
            require(archive.read(BASE+rel(src))==src.read_bytes(), 'Starter is out of date: '+rel(src))
        video = archive.read(BASE+rel(REEL))
        require(video[4:8]==b'ftyp' and 100000 < len(video) < 8*1024*1024, 'Bad preview')
        html = (ROOT/'index.html').read_text(encoding='utf8')
        for target in re.findall(r'(?:src|href|poster)="([^"]+)"',html):
            if target.startswith('https://') or target.startswith('#'):
                continue
            require(BASE+target in required,'Missing link: '+target)


def build(members):
    with tempfile.TemporaryDirectory(dir=DIST) as temp:
        temp=Path(temp)
        clip=temp/'preview.mp4'
        subprocess.run(['ffmpeg','-nostdin','-v','error','-i',str(REEL),'-vf',
                        'scale=960:540:flags=lanczos,fps=24','-c:v','libx264','-crf','25',
                        '-preset','slow','-threads','4','-pix_fmt','yuv420p','-c:a','aac',
                        '-b:a','128k','-movflags','+faststart',str(clip)],check=True)
        report=json.loads(subprocess.check_output(['ffprobe','-v','error','-of','json','-show_streams',str(clip)]))
        v,a=report['streams']
        require((v['codec_name'],v['nb_frames'],v['width'],v['height'])==('h264','720',960,540),'Preview dimensions')
        require(a['codec_name']=='aac' and abs(float(a['duration'])-30)<.05, 'Preview sound')
        dest=temp/BUNDLE.name
        with ZipFile(dest,'x',ZIP_DEFLATED,compresslevel=9) as z:
            for file in members:
                z.write(file,BASE+rel(file))
            z.write(clip,BASE+rel(REEL),compress_type=ZIP_STORED)
        validate_bundle(dest,members)
        dest.replace(BUNDLE)
        manifest=temp/SUMS.name
        manifest.write_bytes(checksum_list().encode('ascii'))
        manifest.replace(SUMS)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build',action='store_true',help='Rebuild the starter using FFmpeg and FFprobe from PATH')
    opts=parser.parse_args()
    files=validate_skill()
    members=files+EXTRA
    if opts.build:
        build(members)
    validate_bundle(BUNDLE,members)
    require(SUMS.read_text(encoding='ascii')==checksum_list(),'Download hash mismatch')
    print(f'OK · {len(files)} skill files · {len(members)+1} starter files · 3 shots · 2 cues · 3 downloads')


if __name__=='__main__':
    main()
