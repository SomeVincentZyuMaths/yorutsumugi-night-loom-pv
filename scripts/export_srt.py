"""Export the two public SubRip tracks using exactly the PV's single-edition clock."""
import argparse
import re
from pathlib import Path

from project import LYRIC, ROOT, TITLE


SOURCE = LYRIC / f'{TITLE}.ja-romaji-zh.srt'
OUT = ROOT / 'subtitles'
STAMP = r'\d{2}:[0-5]\d:[0-5]\d,\d{3}'


def tracks(text):
    chinese, japanese = [], []
    last_end = '00:00:00,000'
    for n, block in enumerate(text.strip().split('\n\n'), 1):
        lines = block.splitlines()
        if len(lines) != 5 or lines[0] != str(n) or not all(s.strip() for s in lines[2:]):
            raise ValueError(f'Cue {n}: expected number, time, Japanese, romaji, Chinese')
        match = re.fullmatch(f'({STAMP}) --> ({STAMP})', lines[1])
        if not match or not last_end <= match[1] < match[2]:
            raise ValueError(f'Cue {n}: invalid or overlapping time range')
        last_end = match[2]
        chinese.append('\n'.join([*lines[:2], lines[4]]))
        japanese.append('\n'.join(lines[:4]))
    if len(chinese) != 30:
        raise ValueError(f'Expected 30 single-edition cues, got {len(chinese)}')
    return {f'night-loom.{lang}.srt': ('\n\n'.join(blocks)+'\n').encode('utf-8')
            for lang, blocks in [('zh-Hans', chinese), ('ja-romaji', japanese)]}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--fetch', action='store_true', help='Fetch timed lyrics and verify album readings first; no audio download.')
    ap.add_argument('--check', action='store_true', help='Compare the public exports without rewriting them.')
    ap.add_argument('--out', type=Path, default=OUT)
    args = ap.parse_args()
    if args.fetch:
        from fetch import fetch_timed_lyrics
        from romaji import build
        fetch_timed_lyrics()
        build()
    if not SOURCE.is_file():
        ap.error('Local trilingual SRT is missing. Use --fetch to retrieve the timed lyrics.')
    exports = tracks(SOURCE.read_text(encoding='utf-8-sig'))
    if not args.check:
        args.out.mkdir(parents=True, exist_ok=True)
    for name, data in exports.items():
        path = args.out / name
        if args.check:
            if not path.is_file() or path.read_bytes() != data:
                raise SystemExit(f'Missing or outdated: {path}')
        else:
            path.write_bytes(data)
        print(f'{name}: 30 cues, {len(data)} bytes')


if __name__ == '__main__':
    main()
