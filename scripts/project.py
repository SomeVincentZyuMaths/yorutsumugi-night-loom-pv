from pathlib import Path
import os

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / 'temp' / '02-宋体与罗马音'
WORK = Path(os.environ.get('YORU_WORK', str(STUDY / '.runtime')))
TRACK = 1883383605
TITLE = 'よるつむぎ'
AUDIO = ROOT / 'music' / 'MIMI - よるつむぎ (feat. 初音ミク).mp3'
LYRIC = ROOT / 'lyric'
OLD_MOVIE = ROOT / 'output' / '01' / 'よるつむぎ - 夜纺 [Typography PV].mp4'
OUT = ROOT / 'output' / '02-宋体与罗马音'
MOVIE = OUT / '夜纺 - 宋体与罗马音 1080p60.mp4'
