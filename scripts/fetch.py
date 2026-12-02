"""Fetch the public single edition; no account, client signatures, or private keys."""
import argparse
import hashlib
import json
import re
import subprocess
import tempfile
import urllib.request as ur
from pathlib import Path

from project import AUDIO, LYRIC, TITLE, TRACK, WORK

BASE = 'https://music.163.com'
HEADERS = {'User-Agent': 'Mozilla/5.0', 'Referer': BASE + '/'}


def request(url):
    with ur.urlopen(ur.Request(url, headers=HEADERS), timeout=35) as r:
        return r.read()


def export(path, data, refresh):
    if path.exists() and path.read_bytes() == data:
        return
    if path.exists() and not refresh:
        raise SystemExit(f'Local file differs: {path}. Back it up and use --refresh if wanted.')
    path.write_bytes(data)


def textdata(s):
    return (s.replace('\r\n', '\n').strip() + '\n').encode('utf-8')


def lrc_rows(text):
    rows = []
    for line in text.splitlines():
        m = re.match(r'^\[(\d+):(\d+)(?:[.:](\d+))?\](.*)$', line)
        if m and m[4].strip():
            ms = (int(m[1]) * 60 + int(m[2])) * 1000 + int(((m[3] or '0') + '000')[:3])
            rows.append((ms, m[4].strip(), line[:m.start(4)]))
    return rows


def bilingual(raw, refresh):
    ja,zh=lrc_rows(raw['lrc']),lrc_rows(raw['tlyric'])
    assert ja and len(ja)==len(zh)
    def nearest(rows,ms):
        hit=min(rows,key=lambda row:abs(row[0]-ms));assert abs(hit[0]-ms)<=250,(ms,hit[0]);return hit[1]
    # Standard LRC players often discard one of two events with an identical time stamp.
    # One bilingual event per time stamp, plus a genuinely two-line SRT for video editors.
    head='[ti:よるつむぎ]\n[ar:MIMI / 初音ミク]\n[au:MIMI]\n'
    ja_text=head+'\n'.join(stamp+txt for ms,txt,stamp in ja)
    dual=head+'\n'.join(stamp+txt+'　／　'+nearest(zh,ms) for ms,txt,stamp in ja)
    export(LYRIC / f'{TITLE}.ja.lrc',textdata(ja_text),refresh)
    export(LYRIC / f'{TITLE}.ja-zh.lrc',textdata(dual),refresh)
    def srt_time(ms):return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}'
    blocks=[]; wt=lrc_rows(raw['ytlrc'])
    for idx,(m,d,content) in enumerate(re.findall(r'^\[(\d+),(\d+)\](.*)$',raw['yrc'],re.M),1):
        m,d=int(m),int(d);words=''.join(re.findall(r'\(\d+,\d+,[^)]*\)([^()]*)',content)).strip()
        blocks.append(f'{idx}\n{srt_time(m)} --> {srt_time(m+d)}\n{words}\n{nearest(wt,m)}')
    assert len(blocks)==len(ja)
    export(LYRIC / f'{TITLE}.ja-zh.srt',textdata('\n\n'.join(blocks)),refresh)


def fetch_timed_lyrics(refresh=False):
    """Fetch and save only the single's timed texts. No audio, account, or FFmpeg."""
    LYRIC.mkdir(parents=True, exist_ok=True)
    api = f'{BASE}/api/song/lyric/v1?id={TRACK}&lv=-1&kv=-1&tv=-1&rv=-1&yv=-1&ytv=-1&yrv=-1'
    data = json.loads(request(api))
    assert data.get('code') == 200
    raw = {k: data.get(k, {}).get('lyric','') for k in ('lrc','tlyric','yrc','ytlrc')}
    assert lrc_rows(raw['lrc']) and lrc_rows(raw['tlyric']) and lrc_rows(raw['ytlrc']) and re.search(r'^\[\d+,\d+\]\(\d+,',raw['yrc'],re.M)
    for key, suffix in [('tlyric','zh-Hans.lrc'),('yrc','ja.yrc'),('ytlrc','zh-Hans.wordtime.lrc')]:
        export(LYRIC / f'{TITLE}.{suffix}',textdata(raw[key]),refresh)
    bilingual(raw,refresh)
    return api, data, len(lrc_rows(raw['lrc'])), len(lrc_rows(raw['tlyric']))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--refresh', action='store_true'); ap.add_argument('--local-formats',action='store_true',help='Regenerate the standardized LRC/SRT from local tracks only.');args = ap.parse_args()
    AUDIO.parent.mkdir(exist_ok=True); LYRIC.mkdir(exist_ok=True); WORK.mkdir(parents=True, exist_ok=True)
    if args.local_formats:
        keys={'lrc':'ja.lrc','tlyric':'zh-Hans.lrc','yrc':'ja.yrc','ytlrc':'zh-Hans.wordtime.lrc'}
        bilingual({k:(LYRIC/f'{TITLE}.{v}').read_text(encoding='utf8') for k,v in keys.items()},args.refresh);print('Local LRC / SRT ready.');return
    detail = json.loads(request(f'{BASE}/api/song/detail/?id={TRACK}&ids=%5B{TRACK}%5D'))['songs'][0]
    assert detail['id'] == TRACK and detail['name'] == TITLE and any(x['name']=='MIMI' for x in detail['artists'])
    url = f'{BASE}/song/media/outer/url?id={TRACK}.mp3'
    audio = AUDIO.read_bytes() if AUDIO.exists() and not args.refresh else request(url)
    # Reject login pages, format substitutions and short previews instead of silently muxing them.
    with tempfile.TemporaryDirectory(dir=WORK) as td:
        candidate = Path(td) / 'audio.mp3'; candidate.write_bytes(audio)
        probe = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(candidate)]))
        duration = float(probe['format']['duration'])
        assert probe['streams'][0]['codec_name'] == 'mp3' and abs(duration - detail['duration']/1000) < 1.5, (duration, detail['duration'])
    export(AUDIO, audio, args.refresh)
    api, data, ja_count, zh_count = fetch_timed_lyrics(args.refresh)
    meta = {'song_id':TRACK, 'title':TITLE,'artists':[a['name'] for a in detail['artists']],
            'source':f'{BASE}/song?id={TRACK}','public_audio':url, 'lyrics_endpoint':api,
            'duration_s':duration, 'source_bitrate':probe['format'].get('bit_rate'), 'sha256':hashlib.sha256(audio).hexdigest(),
            'lyric_contributor':data.get('lyricUser',{}).get('nickname'), 'translation_contributor':data.get('transUser',{}).get('nickname')}
    export(LYRIC / 'source.json',textdata(json.dumps(meta,ensure_ascii=False,indent=2)),args.refresh)
    print(f'OK: track {TRACK}, {duration:.3f}s, {ja_count} LRC / {zh_count} translation rows; full MP3 + YRC verified.')


if __name__ == '__main__': main()
