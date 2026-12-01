"""Typeset three V2.1 jackets from the film's plates. No music or lyric input."""
import argparse
import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

from direction import SHOTS
from glass import Glass
from project import ROOT, TITLE
from typecase import find_font
from v21 import OUT21, STUDY21


W, H, SS = 1920, 1080, 2
RESAMPLE = Image.Resampling.LANCZOS


@dataclass(frozen=True)
class Jacket:
    name: str
    shot: int          # zero-based plate number in the film
    centre: tuple
    size: int
    halo: int
    angles: tuple
    clock: float


JACKETS = (
    Jacket('封面01 - 纸上盛放.jpg', 9, (1348, 520), 376, 400, (.22, -.12, .09), 158.5),
    Jacket('封面02 - 蓝夜纺锤.jpg', 0, (583, 533), 316, 393, (.19, 1.02, -.49), 7.4),
    Jacket('封面03 - 绯色线结.jpg', 6, (960, 420), 246, 247, (.14, -.13, -.46), 110.5),
)


@lru_cache(None)
def face(role, size, weight=None):
    win = Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts'
    fonts = ROOT / 'assets/fonts'
    options = {
        'cn': ('YORU_CN_FONT', fonts / 'NightLoomSongSC.ttf'),
        'jp': ('YORU_JP_FONT', fonts / 'NightLoomMincho.ttf'),
        'title': ('YORU_TITLE_FONT', win / 'pala.ttf'),
        'label': ('YORU_LABEL_FONT', win / 'corbel.ttf'),
    }
    font = ImageFont.truetype(find_font(*options[role]), round(size * SS))
    if weight is not None:
        font.set_variation_by_axes([weight])
    return font


def rgba(ink, alpha=1):
    return tuple(round(255 * v) for v in (*ink, alpha))


class Press:
    def __init__(self, img, palette):
        self.d = ImageDraw.Draw(img, 'RGBA')
        self.ink, self.red, self.muted, self.metal = palette[2:6]

    def line(self, xys, ink, width=1, alpha=1):
        points = [(round(x*SS), round(y*SS)) for x, y in xys]
        self.d.line(points, fill=rgba(ink, alpha), width=max(1, round(width*SS)), joint='curve')

    def path(self, knots):
        # Two joined cubic Beziers laid into the paper before the engraved plate.
        samples = []
        for i in range(0, len(knots)-1, 3):
            controls = knots[i:i+4]
            for j in range(101):
                t = j / 100
                weights = ((1-t)**3, 3*(1-t)**2*t, 3*(1-t)*t*t, t**3)
                samples.append(tuple(sum(w*v[n] for w,v in zip(weights,controls)) for n in (0,1)))
        self.line(samples, self.red, 1.8, .52)

    def text(self, x, y, value, font, ink=None, anchor='ls'):
        self.d.text((x*SS,y*SS), value, font=font, fill=rgba(ink or self.ink), anchor=anchor)

    def caps(self, x, y, value, size=23, spacing=2, right=False):
        f = face('label', size)
        steps = [f.getlength(c)/SS + spacing for c in value]
        if right:
            x -= sum(steps) - spacing
        for c, dx in zip(value, steps):
            self.text(x, y, c, f, self.muted)
            x += dx

    def credit(self, x, y, *, centred=False):
        # Two names share a baseline but use the film's Latin / Japanese faces.
        a, b = face('title', 57), face('jp', 52, 570)
        aw, bw = a.getlength('MIMI')/SS, b.getlength('初音ミク')/SS
        if centred:
            x -= (aw + bw + 70) / 2
        self.text(x, y, 'MIMI', a)
        self.line([(x+aw+23,y+2),(x+aw+45,y-42)], self.red, 3)
        self.text(x+aw+70, y, '初音ミク', b)

    def colophon(self, plate, motif):
        # Interlaced shuttle mark from the opening credits.
        for polygon in (((-17,0),(-6,-12),(7,0),(-6,12),(-17,0)),
                        ((-4,0),(7,-12),(19,0),(7,12),(-4,0)), ((-12,6),(13,-6))):
            self.line([(290+1.35*x,95+1.35*y) for x,y in polygon], self.red, 2.6)
        self.text(334, 107, 'NIGHT LOOM', face('title', 39))
        self.caps(1648, 102, 'A TYPOGRAPHIC NOCTURNE', right=True)
        self.line([(116,952),(1804,952)], self.metal, 1, .53)
        self.line([(272,952),(374,952)], self.red, 3)
        self.caps(272, 1002, f'PLATE  {plate:02}    /    {motif}', size=24, spacing=1.7)
        self.caps(1648, 1002, 'EDITION   2.1', size=24, right=True)

    def eyebrow(self, x, y, name):
        self.line([(x,y-8),(x+56,y-8)], self.red, 3)
        self.caps(x+76, y, name, size=25, spacing=1.6)


def bloom(p):
    p.eyebrow(294, 286, 'X   /   FULL BLOOM')
    p.text(279, 579, '夜纺', face('cn', 266))
    p.text(296, 704, TITLE, face('jp', 84, 610), p.red)
    p.credit(303, 820)


def spindle(p):
    p.eyebrow(986, 255, 'I   /   OVERTURE')
    p.text(966, 458, 'よる', face('jp', 169, 650))
    p.text(1064, 630, 'つむぎ', face('jp', 169, 650))
    p.text(1000, 742, '夜纺', face('cn', 85), p.red)
    p.credit(1004, 845)


def trefoil(p):
    font = face('cn', 232)
    p.text(488, 548, '夜', font, anchor='ms')
    p.text(1434, 548, '纺', font, anchor='ms')
    p.text(960, 779, TITLE, face('jp', 97, 650), anchor='ms')
    p.credit(960, 874, centred=True)


THREADS = (
    ((-40,882),(368,835),(665,948),(960,683),(1280,360),(1604,576),(1970,768)),
    ((-40,231),(291,193),(436,453),(611,574),(808,967),(1300,935),(1970,890)),
    ((-40,667),(313,699),(621,547),(954,454),(1276,363),(1552,251),(1970,291)),
)


def print_jacket(g, spec, index):
    shot = SHOTS[spec.shot]
    g.target()
    g.ground(spec.clock, shot.palette, spec.centre, spec.halo, (31, -19), .6)
    paper = g.still()
    Press(paper, shot.palette).path(THREADS[index])
    # Upload paper first so the thread passes BEHIND the 3-D sculpture.
    g.tex.write(paper.convert('RGBA').tobytes(), alignment=1)
    g.sculpture(shot.mesh, spec.centre, spec.size, spec.angles, 0, 1, spec.clock, shot.palette, .35, .18)
    image = g.still()
    press = Press(image, shot.palette)
    press.colophon(spec.shot+1, ('OPEN BLOSSOM','SILK SPINDLE','TREFOIL KNOT')[index])
    (bloom, spindle, trefoil)[index](press)
    return image.resize((W,H), RESAMPLE)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out', type=Path, default=OUT21)
    ap.add_argument('--overview', type=Path, help='Also write a three-up preview for the repository.')
    ap.add_argument('--proof', action='store_true', help='Check small cards and centre crops in temp/.')
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    glass = Glass(W*SS, H*SS, meshes={SHOTS[j.shot].mesh for j in JACKETS})
    images = []
    for i, j in enumerate(JACKETS):
        target = args.out/j.name
        print_jacket(glass, j, i).save(target, quality=92, subsampling=0, optimize=True)
        with Image.open(target) as file:
            assert file.format == 'JPEG' and file.size == (W,H) and file.mode == 'RGB'
            images.append(file.copy())
        print(f'{target.name}: {target.stat().st_size:,} bytes')
    if args.overview:
        board = Image.new('RGB', (3*480+2*8,270), '#29242a')
        for i, image in enumerate(images):
            board.paste(image.resize((480,270), RESAMPLE), (488*i,0))
        args.overview.parent.mkdir(parents=True, exist_ok=True)
        board.save(args.overview, quality=92, subsampling=0, optimize=True)
    if args.proof:
        out = STUDY21/'封面校样'
        out.mkdir(parents=True, exist_ok=True)
        board = Image.new('RGB', (3*332,438), '#28252b')
        for i, image in enumerate(images):
            board.paste(image.resize((320,180), RESAMPLE), (6+332*i,4))
            board.paste(ImageOps.fit(image, (320,240), method=RESAMPLE), (6+332*i,194))
        board.save(out/'缩略图与居中裁切.jpg', quality=93, subsampling=0)


if __name__ == '__main__':
    main()
