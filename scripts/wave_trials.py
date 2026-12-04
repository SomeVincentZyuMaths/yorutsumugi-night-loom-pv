"""V2.1 thread studies and the selected full-length C master for Bilibili."""
import argparse
from math import exp
import subprocess

import moderngl as gl
import numpy as np
from scipy.interpolate import PchipInterpolator

from direction import END, SHOTS, path_point
from glass import TYPE_V, uniforms
from project import AUDIO, ROOT
from render import encode
from typecase import tint
from v21 import Film21, PrintGlass


START, STOP, FPS = 47., 57., 60
STUDY = ROOT / 'temp' / '02.1-波形试镜'
OUT = ROOT / 'output' / '02.1-波形试镜'
MASTER_DIR = '02.1-C双面波纹换源版'
MASTER = ROOT / 'output' / MASTER_DIR / '夜纺 V2.1 - C双面波纹 - 1080p60.mp4'
NAMES = {'A': '一根丝线', 'B': '丝线与短柱', 'C': '双面波纹'}
X = np.linspace(80., 1840., 12)             # low to high, even on right-hand plates
KNOTS = np.r_[-120., X, 2060.]
POINTS = np.unique(np.r_[np.linspace(-120., 2060., 185), X])


class Bands:
    """A time-indexed envelope, not an oscillator. Analyze the whole track once."""
    sr, hop, window = 22050, 220, 2048

    def __init__(self, audio=AUDIO):
        raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-nostdin', '-i', str(audio),
            '-map', '0:a:0', '-ac', '1', '-ar', str(self.sr), '-f', 'f32le', '-'])
        pcm = np.frombuffer(raw, '<f4')
        frames = np.lib.stride_tricks.sliding_window_view(
            np.pad(pcm, self.window//2), self.window)[::self.hop]
        hz = np.fft.rfftfreq(self.window, 1 / self.sr)
        edges = np.geomspace(45., 9800., len(X)+1)
        bins = [np.flatnonzero((hz >= a) & (hz < b)) for a, b in zip(edges, edges[1:])]
        hann = np.hanning(self.window).astype('f4')
        levels = np.empty((len(frames), len(X)), 'f4')
        for i in range(0, len(frames), 384):
            block = frames[i:i+384]
            power = np.abs(np.fft.rfft(block*hann, axis=1))**2
            levels[i:i+len(block)] = np.stack(
                [np.log1p(np.sqrt(power[:, ix].mean(axis=1))) for ix in bins], axis=1)

        # Normalize the bands individually so quiet treble can still leave a mark.
        lo, hi = np.percentile(levels, [12, 97], axis=0)
        sustain = np.clip((levels-lo) / np.maximum(hi-lo, 1.e-6), 0, 1)
        flux = np.maximum(0., np.diff(levels, axis=0, prepend=levels[:1]))
        onset = np.clip(flux / np.maximum(np.percentile(flux, 97, axis=0), 1.e-6), 0, 1)
        target = sustain**2 * (.70 + .30*onset)
        self.env = np.empty_like(levels)
        state = np.zeros(len(X))
        attack, release = (1-exp(-self.hop/(self.sr*t)) for t in (.023, .125))
        for i, row in enumerate(target):
            state += (row-state) * np.where(row > state, attack, release)
            self.env[i] = state

    def heights(self, t, energy):
        i = np.clip(t*self.sr/self.hop, 0, len(self.env)-1)
        a = int(i); f = i-a
        level = self.env[a]*(1-f) + self.env[min(a+1, len(self.env)-1)]*f
        # Keep a locally strong instrument legible on the sloping print-wall arc.
        # No artificial alternating pattern: a flat spectrum stays flat here.
        padded = np.pad(level, 1, mode='edge')
        neighbors = .5*(padded[:-2]+padded[2:])
        return (24.+128.*energy)*np.clip(level+.50*(level-neighbors), 0, 1)


# These are the same rule quads as the regular underlay, but only the new ink
# samples V2.1's live, feathered glyph mask. The old registration arcs do not.
RULE = '''#version 330
in vec2 local; flat in vec2 halfsize; flat in int rule; in vec4 tint;
uniform sampler2D inkMap;uniform vec2 viewSize;out vec4 frag;
void main(){if(rule!=1)discard;
    vec2 w=max(fwidth(local),vec2(.001));
    vec2 cov=clamp((halfsize-abs(local))/w+.5,0.,1.)*min(vec2(1.),halfsize*2./w);
    float ink=texture(inkMap,gl_FragCoord.xy/viewSize).r;
    frag=vec4(tint.rgb,tint.a*cov.x*cov.y*(1.-smoothstep(.04,.82,ink)));}'''


class WaveGlass(PrintGlass):
    def __init__(self,w,h):
        super().__init__(w,h)
        self.wave = self.ctx.program(vertex_shader=TYPE_V, fragment_shader=RULE)
        self.wave_vao = self.ctx.vertex_array(self.wave, [(self.tb,'4f 4f 4f 2f /i',
                                      'pose','region','color','rotation')])
        uniforms(self.wave, footprint=1920/w, inkMap=1, viewSize=(w,h))

    def wave_ink(self, records):
        if records:
            self.inks[2].use(1)
            self.tb.write(np.asarray(records, dtype='f4'))
            self.wave_vao.render(gl.TRIANGLES, vertices=6, instances=len(records))


class WaveFilm(Film21):
    glass_type = WaveGlass

    def __init__(self):
        super().__init__(1920, 1080)
        self.bands = Bands(); self.style = 'A'; self.pending = []

    def thread(self, j, t, cam, alpha, beat):
        # Queue only the thread, until THIS page's caption/folio mask is ready.
        self.pending.append((j, alpha))

    def prepare_type(self, q, t, cam, a, stage, beat):
        result = super().prepare_type(q,t,cam,a,stage,beat)
        self.c.begin()
        energy, onset, _, _ = self.score.at(t)
        heights = self.bands.heights(t, energy)
        curve = PchipInterpolator(KNOTS, np.r_[0., heights, 0.])
        for j, alpha in self.pending:
            self.stroke(j,t,cam,alpha,onset,curve,heights)
        self.g.wave_ink(self.c.records)
        self.pending.clear()
        return result

    def stroke(self, j, t, cam, alpha, onset, curve, heights):
        c = self.c; c.view = cam.view(j,.53)
        red, muted = cam.palette[3:5]
        reverse = SHOTS[j].side == 'R'

        def base(x):
            u = ((1920-x if reverse else x)+120)/2180
            return path_point(u,j)[1]

        head_x, _ = path_point((.04+t*.037+j*.146)%1, j)
        xs = np.sort(np.r_[POINTS, head_x])
        ys = np.array([base(x) for x in xs]); h = curve(xs)
        amplitude = .5 if self.style=='C' else 1.
        def line(points, color, width, opacity, highlight=False):
            last = None
            for x, y in zip(xs, points):
                if last is not None:
                    glow = max(0., 1.-abs((last[0]+x)*.5-head_x)/95.) if highlight else 0.
                    c.line(*last,x,y,width+1.05*glow,tint(color,alpha*(opacity+.20*glow)))
                last = (x,y)
        if self.style == 'B':
            for x, height in zip(X, heights):
                y = base(x)
                c.line(x,y,x,y-height,1.35,tint(muted,.55*alpha))
        if self.style == 'C':
            line(ys+amplitude*h, red, 1.55, .45)
        line(ys-amplitude*h, red, 1.8, .69, True)
        c.disc(head_x,base(head_x)-amplitude*float(curve(head_x)),
               3.1+.95*onset,tint(red,.95*alpha),10)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    action = ap.add_mutually_exclusive_group()
    action.add_argument('--style', choices=['all', *NAMES], default='all')
    action.add_argument('--master-c', action='store_true', help='Full C with watermark-safe credits in a separate folder.')
    ap.add_argument('--replace', action='store_true', help='Replace only the file(s) selected by this command.')
    args = ap.parse_args()
    if args.master_c:
        if MASTER.exists() and not args.replace: raise FileExistsError(MASTER)
        film = WaveFilm(); film.style = 'C'
        # At the supplied player scale the white signature begins near design x=1550.
        # Keep even the right edge of the smaller VOCAL line at x=1504.
        film.credit_dx = -320
        assert abs(film.score.duration-END) < 1/FPS
        encode(film,0.,END,FPS,MASTER,'auto',args.replace,work=ROOT/'temp'/MASTER_DIR/'.runtime',
               title='よるつむぎ — 夜纺 | NIGHT LOOM V2.1 · C 双面波纹')
        return
    keys = list(NAMES) if args.style=='all' else [args.style]
    paths = {k: OUT / f'{k} - {NAMES[k]}.mp4' for k in keys}
    for path in paths.values():
        if path.exists() and not args.replace: raise FileExistsError(path)
    film = WaveFilm()
    for k, path in paths.items():
        film.style = k
        encode(film,START,STOP,FPS,path,'auto',args.replace,work=STUDY/'.runtime',
               chapter_text=';FFMETADATA1\n',title=f'夜纺 V2.1 — {k} · {NAMES[k]}')


if __name__ == '__main__':
    main()
