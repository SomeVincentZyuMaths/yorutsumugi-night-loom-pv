"""Optional font asset rebuild: an OFL, genuine SC regional face at caption weight, not a JP fallback."""
import argparse,hashlib,os
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from project import ROOT,LYRIC

FONT=ROOT/'assets/fonts/NightLoomSongSC.ttf'
SHA='a4aed9985a5916fbf6690456f8732a9fccd517938e353165d4142b4f11a39280'
WEIGHT=580


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--source',type=Path,default=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts/NotoSerifSC-VF.ttf');args=ap.parse_args()
    src=args.source;assert hashlib.sha256(src.read_bytes()).hexdigest()==SHA,'Use the documented Noto Serif SC build.'
    f=TTFont(src,recalcTimestamp=False);copyright=f['name'].getDebugName(0);assert 'Open Font License' in f['name'].getDebugName(13)
    chars=set('夜纺旧版新版对照罗马音与简体宋体中文字幕画面原字橙色词调逐句校验，。！？…　')
    for p in LYRIC.glob('*.zh-Hans*.lrc'):chars.update(p.read_text(encoding='utf8'))
    chars.update(map(chr,range(32,127)));required={ord(c) for c in chars if not c.isspace()};assert required<=set(f.getBestCmap()),required-set(f.getBestCmap())
    opt=subset.Options();opt.name_IDs=['*'];opt.name_languages=['*'];opt.layout_features=['*'];ss=subset.Subsetter(options=opt);ss.populate(unicodes=required|{32,0x3000});ss.subset(f)
    f=instantiateVariableFont(f,{'wght':WEIGHT},inplace=True);names={1:'Night Loom Song SC',2:'Regular',3:'NightLoomSongSC580:02',4:'Night Loom Song SC',6:'NightLoomSongSC',16:'Night Loom Song SC',17:'Regular',25:'NightLoomSongSC'}
    for rec in f['name'].names:
        if rec.nameID in names:rec.string=names[rec.nameID].encode(rec.getEncoding(),errors='replace')
    f.save(FONT);license=(FONT.parent/'OFL.txt').read_text(encoding='utf8');license=license[license.index('This Font Software is licensed'):]
    (FONT.parent/'OFL-SC.txt').write_text(copyright+'\n\n'+license,encoding='utf8');print(f'{FONT.name}: {FONT.stat().st_size} bytes; Noto Serif SC weight {WEIGHT}; {len(required)} graph characters covered.')


if __name__=='__main__':main()
