"""Optional asset rebuild: pip install fonttools; run after fetch.py. Runtime needs no network/fonttools."""
import hashlib
import urllib.request
from fontTools import subset
from fontTools.ttLib import TTFont
from project import WORK,ROOT,LYRIC

REV='8a7c74854f766ae441c7584925cc0ec626fc5aa6'
BASE=f'https://raw.githubusercontent.com/google/fonts/{REV}/ofl/notoserifjp/'
SHA='2fd527ba12b6a44ec30d796d633360da0aeba6c5d4af1304ce12bb4dc15a7dfc'


def main():
    WORK.mkdir(parents=True,exist_ok=True); dest=ROOT/'assets'/'fonts';dest.mkdir(parents=True,exist_ok=True)
    src=WORK/'NotoSerifJP.ttf'; license_file=WORK/'NotoSerifJP-OFL.txt'
    if not src.exists(): urllib.request.urlretrieve(BASE+'NotoSerifJP%5Bwght%5D.ttf',src)
    assert hashlib.sha256(src.read_bytes()).hexdigest()==SHA, 'Unexpected upstream font.'
    if not license_file.exists(): urllib.request.urlretrieve(BASE+'OFL.txt',license_file)
    (dest/'OFL.txt').write_bytes(license_file.read_bytes()); f=TTFont(src,recalcTimestamp=False)
    extra='夜紡初音経緯糸針月標本余韻残響軌道薄明織機波形花脈結目絹束版画鉱石図譜録終幕間序光層声咲空影刻点線弦回転澪歌詞曲白紙一二三四五六七八九十星夜明け月相記憶'
    chars=set(range(32,127))|set(range(0x3000,0x3100))|set(range(0xff01,0xff60))|set(map(ord,extra+''.join(p.read_text(encoding='utf8') for p in LYRIC.glob('*.yrc'))))
    opt=subset.Options(); opt.name_IDs=['*']; opt.name_languages=['*']; opt.layout_features=['*']; ss=subset.Subsetter(options=opt); ss.populate(unicodes=chars);ss.subset(f)
    for rec in f['name'].names:
        names={1:'Night Loom Mincho',2:'Regular',3:'NightLoomMincho:Archive01',4:'Night Loom Mincho',6:'NightLoomMincho',16:'Night Loom Mincho',17:'Regular',25:'NightLoomMincho'}
        if rec.nameID in names:rec.string=names[rec.nameID].encode(rec.getEncoding(),errors='replace')
    f.save(dest/'NightLoomMincho.ttf'); print('Subset:',(dest/'NightLoomMincho.ttf').stat().st_size,'bytes')


if __name__=='__main__': main()
