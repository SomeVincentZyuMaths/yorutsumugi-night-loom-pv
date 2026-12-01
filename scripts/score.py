"""Read native YRC syllables; measure a beat grid and transient envelopes from the actual mix."""
from dataclasses import dataclass
from functools import lru_cache
import hashlib
import re
import subprocess

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import correlate, find_peaks
from project import AUDIO, TITLE, LYRIC, WORK
from fetch import lrc_rows


@dataclass(frozen=True)
class Cue:
    idx: int
    start: float
    end: float
    glyphs: tuple
    zh: str
    split: int


# Breaks are glyph positions, not embedded lyrics. Short holds keep special cuts single-line.
BREAKS = (4,6,7,5,3,6,0,7,2,4,9,7,8,8,7,7,0,6,5,3,0,5,6,7,0,6,6,0,7,2)


@lru_cache()
def cues():
    raw = (LYRIC / f'{TITLE}.ja.yrc').read_text(encoding='utf8')
    translations = lrc_rows((LYRIC / f'{TITLE}.zh-Hans.wordtime.lrc').read_text(encoding='utf8'))
    rows = []
    for ms, dur, runs in re.findall(r'^\[(\d+),(\d+)\](.*)$',raw,re.M):
        ms, dur = int(ms), int(dur)
        g = []
        for tm, span, word in re.findall(r'\((\d+),(\d+),[^)]*\)([^()]*)', runs):
            # A YRC token can contain several letters, punctuation or a separator.
            for j,ch in enumerate(word):
                g.append((ch,(int(tm)+j*int(span)/len(word))/1000, max(.03,int(span)/len(word)/1000)))
        hit = min(translations,key=lambda row:abs(row[0]-ms))
        assert abs(hit[0]-ms) < 300, (ms,hit[0])
        idx = len(rows); rows.append(Cue(idx,ms/1000,(ms+dur)/1000,tuple(g),re.sub(r'\s+','　',hit[1]),BREAKS[idx]))
    assert len(rows) == len(BREAKS)
    return rows


def normal(x, floor=10, top=93):
    lo, hi = np.percentile(x,[floor,top]); return np.clip((x-lo)/max(1e-8,hi-lo),0,1)


class Score:
    def __init__(self,work=WORK):
        work.mkdir(parents=True,exist_ok=True)
        key = hashlib.sha256(AUDIO.read_bytes()).hexdigest()[:16]
        cache = work / f'score-v2-{key}.npz'
        if not cache.exists():
            sr, hop, n = 22050, 220, 1024
            pcm = subprocess.check_output(['ffmpeg','-v','error','-i',str(AUDIO),'-map','0:a:0','-ac','1','-ar',str(sr),'-f','f32le','-'])
            x = np.frombuffer(pcm,'<f4'); duration = len(x)/sr
            frames = np.lib.stride_tricks.sliding_window_view(np.pad(x,(n//2,n//2)),n)[::hop]
            powers = np.abs(np.fft.rfft(frames*np.hanning(n).astype('f'),axis=1)).astype('f')
            logs = np.log1p(powers*2); flux = np.maximum(0,np.diff(logs,axis=0,prepend=logs[:1])).mean(axis=1)
            novelty = np.maximum(0,flux-gaussian_filter1d(flux,9)); rate = sr/hop
            corr = correlate(novelty-novelty.mean(),novelty-novelty.mean(),mode='full',method='fft')[len(novelty)-1:]
            # Sub-frame fit of a constant period over the whole recording, not just a rounded autocorrelation lag.
            lmin,lmax = int(rate*60/150), int(rate*60/88); lag = lmin + np.argmax(corr[lmin:lmax+1]); coarse=60*rate/lag
            pk,_=find_peaks(novelty,distance=9,prominence=np.percentile(novelty,72)); pt=pk/rate; wt=np.sqrt(novelty[pk])
            bpms=np.arange(coarse-3,coarse+3,.0125); z=np.exp(2j*np.pi*np.outer(bpms/60,pt)) @ wt
            k=int(np.argmax(np.abs(z))); bpm=bpms[k]; period=60/bpm; origin=(np.angle(z[k])/(2*np.pi)*period)%period
            energy=normal(gaussian_filter1d(np.sqrt(np.mean(frames**2,axis=1)),13),4,94)
            attack=normal(gaussian_filter1d(flux,1.35),25,96)
            bass=normal(gaussian_filter1d(np.log1p(powers[:,2:9].mean(axis=1)),3),7,92)
            np.savez(cache, rate=rate,duration=duration,period=period,origin=origin,energy=energy,attack=attack,bass=bass)
        with np.load(cache) as d:
            self.rate,self.duration,self.period,self.origin=map(float,[d[k] for k in ('rate','duration','period','origin')]); self.curves=[d[k] for k in ('energy','attack','bass')]
        self.cues=cues()

    def at(self,t):
        pos=min(max(t*self.rate,0),len(self.curves[0])-1.00001); i=int(pos); f=pos-i
        energy,attack,bass=[float(a[i]*(1-f)+a[i+1]*f) for a in self.curves]
        phase=((t-self.origin)/self.period)%1
        return float(energy),float(attack),float(bass),float((1-phase)**3 * (.25+.75*energy))


if __name__=='__main__':
    s=Score(); print(f'{len(s.cues)} cues; PCM {s.duration:.3f}s; grid {60/s.period:.3f} BPM at {s.origin:.3f}s')
