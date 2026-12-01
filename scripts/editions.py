"""Make a compact edition; optionally add chapter navigation to an already-rendered, untagged master."""
import argparse,json,os,subprocess,tempfile,time
from pathlib import Path
from project import MOVIE,WORK,OUT
from chapters import NAMES,ffmeta
from render import nvenc_ok

SHARE=OUT/'夜纺 - 宋体与罗马音 720p60.mp4'
INDEX=OUT/'editions.json'


def current_share():
    if INDEX.exists():
        basename=json.loads(INDEX.read_text(encoding='utf8'))['share']
        if Path(basename).name!=basename:raise ValueError('Invalid edition filename')
        return OUT/basename
    return SHARE


def publish_share(candidate):
    # Some Windows players deny delete-sharing while watching. Never close the player
    # or remove the old file; publish a sibling revision if the lock outlives a short retry.
    for delay in (0,.4,1.2,2.4):
        if delay:time.sleep(delay)
        try:os.replace(candidate,SHARE);return SHARE
        except PermissionError:
            if not SHARE.is_file():raise
    for n in range(2,1000):
        alt=SHARE.with_stem(SHARE.stem+f' v{n}')
        if not alt.exists():candidate.rename(alt);return alt
    raise RuntimeError('No available revision filename')


def probe(p):return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-show_chapters','-of','json',str(p)]))
def essence(p):return subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:v:0','-map','0:a:0','-c','copy','-f','streamhash','-hash','sha256','-'])


def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--apply-chapters',action='store_true');a.add_argument('--share',action='store_true');a.add_argument('--replace',action='store_true');opts=a.parse_args()
    if not opts.share and not opts.apply_chapters:a.error('Choose --share or --apply-chapters')
    orig=probe(MOVIE);n=int(next(v['nb_frames'] for v in orig['streams'] if v['codec_type']=='video'))
    WORK.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK) as d:
        temp=Path(d);meta=temp/'chapters.txt';meta.write_bytes(ffmeta().encode('utf8'))
        if opts.apply_chapters and len(orig['chapters'])!=len(NAMES):
            candidate=temp/'tagged.mp4';subprocess.run(['ffmpeg','-v','error','-nostdin','-i',str(MOVIE),'-f','ffmetadata','-i',str(meta),'-map','0:v:0','-map','0:a:0','-map_metadata','0','-map_chapters','1','-c','copy','-movflags','+faststart',str(candidate)],check=True)
            assert len(probe(candidate)['chapters'])==len(NAMES) and essence(candidate)==essence(MOVIE),'Remux changed the audio or video packets.'
            os.replace(candidate,MOVIE);print('11 chapters installed; original video and audio packet hashes unchanged.',flush=True)
        if opts.share:
            if SHARE.exists() and not opts.replace:raise SystemExit('Share file exists; pass --replace to replace it.')
            c=['-c:v','h264_nvenc','-preset','p6','-tune','hq','-rc','vbr','-cq','24','-b:v','2600k','-maxrate','3400k','-bufsize','5600k','-spatial-aq','1','-aq-strength','6'] if nvenc_ok() else ['-c:v','libx264','-preset','fast','-crf','22','-maxrate','3400k','-bufsize','5600k']
            candidate=temp/'share.mp4';subprocess.run(['ffmpeg','-v','error','-nostdin','-i',str(MOVIE),'-f','ffmetadata','-i',str(meta),'-map','0:v:0','-map','0:a:0','-map_metadata','0','-map_chapters','1','-vf','scale=1280:720:flags=lanczos',*c,'-profile:v','high','-g','120','-c:a','copy','-movflags','+faststart',str(candidate)],check=True)
            info=probe(candidate);v=next(s for s in info['streams'] if s['codec_type']=='video');assert int(v['nb_frames'])==n and (v['width'],v['height'])==(1280,720) and len(info['chapters'])==11
            dest=publish_share(candidate);INDEX.write_text(json.dumps({'master':MOVIE.name,'share':dest.name},ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(f'Share edition: {dest.name}, {dest.stat().st_size/2**20:.1f} MiB',flush=True)


if __name__=='__main__':main()
