"""Render the 11 V2.1 plates as standalone 1280x720 prints. No audio or lyrics."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw

from direction import END, SHOTS, motif_pose
from glass import Glass
from project import ROOT
from v21 import NAMES
from v21_covers import face, SS


OUT = ROOT / 'docs' / 'plates'
SIZE = (1280, 720)
W, H = 2560, 1440   # 2x oversampling; Glass still uses a 1920x1080 design space

# Sampling time, display scale and vertical offset, in film coordinates.
# The two revisited motifs keep their own pose and palette, not a duplicate export.
VIEWS = (
    (7.4,   265,   0),
    (22.2,  337,   4),
    (50.6,  276,   0),
    (54.0,  347, -12),
    (79.7,  384,   4),
    (94.0,  372,   6),
    (102.9, 320,   0),
    (130.5, 399,   0),
    (144.7, 316,  27),
    (158.5, 310, -14),
    (183.7, 278,   0),
)


def timecode(seconds):
    ms = round(seconds*1000)
    return f'{ms//60000:02}:{ms//1000%60:02}.{ms%1000:03}'


def print_plate(glass, number):
    shot = SHOTS[number-1]
    t, scale, dy = VIEWS[number-1]
    centre = (960, 512 + dy)
    p = shot.palette
    glass.target()
    glass.ground(t, p, centre, 405, (0, 0), .5)
    glass.sculpture(shot.mesh, centre, scale, motif_pose(shot, t), 0, 1, t, p, 0, 0)
    im = glass.still()
    d = ImageDraw.Draw(im, 'RGBA')
    ink, red, muted = [tuple(round(v*255) for v in k) for k in p[2:5]]

    def text(x, y, value, role, px, fill, anchor='ls'):
        f = face(role, px*W/(1920*SS))
        d.text((x*W/1920, y*H/1080), value, font=f, fill=(*fill,255), anchor=anchor)

    def rule(x0, x1, y, fill, alpha=255, width=1):
        d.line((x0*W/1920,y*H/1080,x1*W/1920,y*H/1080), fill=(*fill,alpha), width=width)

    text(106, 98, 'NIGHT LOOM', 'title', 38, ink)
    text(1814, 96, f'PLATE {number:02d}  /  {len(SHOTS):02d}', 'label', 28, muted, 'rs')
    rule(107,1814,906,muted,112)
    rule(107,192,906,red,width=3)
    text(106, 993, NAMES[shot.mesh], 'title', 54, ink)
    text(1814, 961, shot.name.upper(), 'label', 28, muted, 'rs')
    text(1814, 998, f'PV {timecode(shot.start)}', 'label', 28, muted, 'rs')
    return im.resize(SIZE, Image.Resampling.LANCZOS)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out', type=Path, default=OUT)
    opts = ap.parse_args()
    assert len(VIEWS) == len(SHOTS)
    ends = [s.start for s in SHOTS[1:]] + [END]
    assert all(s.start <= v[0] < end for s, v, end in zip(SHOTS, VIEWS, ends, strict=True))
    opts.out.mkdir(parents=True, exist_ok=True)
    glass = Glass(W, H, meshes={shot.mesh for shot in SHOTS})
    for number, shot in enumerate(SHOTS, 1):
        path = opts.out / f'{number:02d}-{shot.mesh}.jpg'
        print_plate(glass, number).save(path, quality=93, subsampling=0, optimize=True)
        print(path.name, path.stat().st_size)


if __name__ == '__main__':
    main()
