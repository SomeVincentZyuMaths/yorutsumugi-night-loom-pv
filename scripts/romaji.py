"""Use the album as a pronunciation witness, never as a clock; take every word time from the single's YRC."""
import argparse,hashlib,json,re,unicodedata
from functools import lru_cache
from pathlib import Path
from fetch import request,lrc_rows
from project import LYRIC,STUDY,TITLE

ALBUM_ID=2108574257
URL=f'https://music.163.com/api/song/lyric/v1?id={ALBUM_ID}&lv=-1&tv=-1&rv=-1&kv=-1&yv=-1&ytv=-1&yrv=-1'
WORDS=LYRIC/f'{TITLE}.romaji.words.json'
# Word spellings only, not lyric lines. Longest-match Japanese segmentation; particles are pronounced (wo -> o).
# Preserve written long vowels as ou / oo / uu for sing-along. The joined sound stream is checked against the album.
VOCAB='''
嗚呼 aa / 明日 ashita / 暖かさ atatakasa / 歩く aruku / 暗く kuraku / 痛い itai / いつも itsumo / 今 ima / 意味 imi / 居て ite / いい ii / 息 iki
薄い usui / 唄う utau / 憂い urei / 征く yuku / 笑える waraeru / 笑ってたくて warattetakute / 覚えてる oboeteru / 奥 oku / お月様 otsukisama
風 kaze / 数 kazu / 感情 kanjou / 変わってく kawatteku / 消えて kiete / 気づけない kizukenai / 傷ついた kizutsuita / 君 kimi / きっと kitto / 今日 kyou
くらい kurai / くれ kure / けれど keredo / 声 koe / 此処 koko / こう kou / やって yatte / 答え kotae / 辛い tsurai / 咲く saku / 寂しさ sabishisa / さらば saraba
最終 saishuu / 少し sukoshi / してて shitete / 知る shiru / しまう shimau / 全部 zenbu / ずっと zutto / 空 sora / そんで sonde
ただ tada / だけ dake / だって datte / たび tabi / 辿った tadotta / 包み込んで tsutsumikonde / 透明 toumei / 遠く tooku / 通り道 toorimichi / 何処 doko
問う tou / 泣いたら naitara / 無い nai / 無くて nakute / なって natte / ならば naraba / 何 nani / 熱 netsu / 乗って notte / ばいばい baibai / 日々 hibi
独り hitori / 触れる fureru / まで made / また mata / 待つ matsu / 満ちて michite / みたい mitai / 無限 mugen / 巡った megutta / 揺らめく yurameku / 揺れる yureru / 揺れて yurete
ゆく yuku / 夜 yoru / 様 you / よう you / を o / は wa / へ e / と to / て te / で de / な na / の no / に ni / か ka / が ga / も mo / よ yo / Ru ru
'''


def vocabulary():
    lex={}
    for row in VOCAB.strip().splitlines():
        for pair in row.split('/'):
            jp,ro=pair.strip().split();assert jp not in lex,jp;lex[jp]=ro.replace('-',' ')
    return sorted(lex.items(),key=lambda kv:-len(kv[0]))


def ja_key(s):return ''.join(c for c in unicodedata.normalize('NFKC',s).casefold() if c.isalnum())
def ro_key(s):return re.sub('[^a-z]','',s.casefold()).replace('wo','o')


def segment(q,lex):
    g=q.glyphs;txt=''.join(ch for ch,_,_ in g); i=0;words=[]
    while i<len(txt):
        if txt[i].isspace():i+=1;continue
        if txt[i] in '？?…！!。、':
            if words:words[-1]['roman']+=unicodedata.normalize('NFKC',txt[i]).replace('...','…')
            i+=1;continue
        for jp,ro in lex:
            if txt.startswith(jp,i):break
        else:raise ValueError(f'Unmapped Japanese token in cue {q.idx+1}, position {i}: {txt[i:]}')
        last=i+len(jp)-1;words.append({'ja':jp,'roman':ro,'start':round(g[i][1],4),'end':round(g[last][1]+g[last][2],4)});i=last+1
    return {'cue':q.idx+1,'start':q.start,'end':q.end,'words':words,'text':' '.join(w['roman'] for w in words)}


def stamp(seconds,srt=False):
    ms=round(seconds*1000);h=ms//3600000;m=ms//60000%60;s=ms//1000%60;frac=ms%1000
    return f'{h:02}:{m:02}:{s:02},{frac:03}' if srt else f'[{m:02}:{s:02}.{frac:03}]'


def build(local=False):
    from score import cues
    source=STUDY/'01-来源';source.mkdir(parents=True,exist_ok=True); pa=source/'album.ja.lrc';pr=source/'album.romaji.lrc'
    if not local or not (pa.exists() and pr.exists()):
        if local:raise FileNotFoundError('No cached album source')
        d=json.loads(request(URL));assert d['code']==200 and d['romalrc']['lyric'];pa.write_text(d['lrc']['lyric'],encoding='utf8');pr.write_text(d['romalrc']['lyric'],encoding='utf8')
    qs=cues();lex=vocabulary();rows=[segment(q,lex) for q in qs];ajr=lrc_rows(pa.read_text(encoding='utf8'));arr=lrc_rows(pr.read_text(encoding='utf8'))
    assert [ms for ms,_,_ in ajr]==[ms for ms,_,_ in arr] and len(ajr)==28
    # Independently compare every album line (even when one album line spans two single cues, or vice versa).
    jp='';roman='';bounds={0:0};vocalise=[]
    for row in rows:
        if row['text']=='ru':vocalise.append(row['cue']);continue
        for w in row['words']:
            jp+=ja_key(w['ja']);roman+=ro_key(w['roman']);bounds[len(jp)]=len(roman)
    assert vocalise==[21];at=0;report=[]
    for (_,j,album_stamp),(_,r,_) in zip(ajr,arr):
        stop=at+len(ja_key(j)); assert jp[at:stop]==ja_key(j),(j,jp[at:stop]); rr=roman[bounds[at]:bounds[stop]];assert rr==ro_key(r),(j,rr,ro_key(r));report.append(f'{album_stamp}  OK  {j}');at=stop
    assert at==len(jp)
    meta={'origin':URL,'origin_song_id':ALBUM_ID,'timing_song_id':1883383605,'matched_album_lines':len(arr),'single_cues':len(rows),'single_only_vocalise':vocalise,'yrc_sha256':hashlib.sha256((LYRIC/f'{TITLE}.ja.yrc').read_bytes()).hexdigest(),'style':'Kana-explicit long vowels; pronounced particles; lexical spaces.','rows':rows};WORDS.write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    (LYRIC/f'{TITLE}.romaji.lrc').write_text('[ti:よるつむぎ]\n[ar:MIMI / 初音ミク]\n'+'\n'.join(stamp(q.start)+row['text'] for q,row in zip(qs,rows))+'\n',encoding='utf8')
    blocks=[f"{row['cue']}\n{stamp(q.start,True)} --> {stamp(q.end,True)}\n{''.join(g[0] for g in q.glyphs)}\n{row['text']}\n{q.zh}" for q,row in zip(qs,rows)]
    (LYRIC/f'{TITLE}.ja-romaji-zh.srt').write_text('\n\n'.join(blocks)+'\n',encoding='utf8')
    audit=STUDY/'03-核验';audit.mkdir(parents=True,exist_ok=True);(audit/'罗马音对齐.txt').write_text('专辑版：28 行日文逐行与读音连续串双重比对通过。\n时间：单曲 YRC；第 21 句哼唱 ru 仅见于单曲。\n\n'+'\n'.join(report)+'\n\n单曲播出顺序：\n'+'\n'.join(f"{stamp(row['start'])} {row['text']}" for row in rows)+'\n',encoding='utf8')
    print(f'{len(arr)} album readings verified -> {len(rows)} single cues; {sum(len(row["words"]) for row in rows)} timed word groups.')


@lru_cache()
def load():
    if not WORDS.exists():raise FileNotFoundError('First run: python scripts/romaji.py')
    d=json.loads(WORDS.read_text(encoding='utf8'));assert len(d['rows'])==30 and d['yrc_sha256']==hashlib.sha256((LYRIC/f'{TITLE}.ja.yrc').read_bytes()).hexdigest(),'YRC changed; rerun romaji.py.'
    return d['rows']


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--local',action='store_true');build(ap.parse_args().local)
