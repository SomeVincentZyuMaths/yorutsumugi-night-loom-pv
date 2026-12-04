"""Public build entry points for Night Loom V2.1. Run one stage at a time."""
import argparse
import os
import subprocess
import sys
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parent


def run(filename, *args):
    env = {**os.environ, 'PYTHONUTF8': '1', 'PYTHONDONTWRITEBYTECODE': '1'}
    subprocess.run([sys.executable, '-B', str(SCRIPTS/filename), *args], check=True, env=env)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    stages = ap.add_subparsers(dest='stage', required=True)
    f = stages.add_parser('fetch', help='Fetch the public single, timed lyrics and album reading check.')
    f.add_argument('--offline', action='store_true', help='Rebuild formats from existing local source files and the cached album readings.')
    m = stages.add_parser('mv', help='Render the 1080p60 master (or a preview / the full QC suite).')
    mode = m.add_mutually_exclusive_group()
    mode.add_argument('--preview', action='store_true', help='12-second excerpt with sound.')
    mode.add_argument('--full', action='store_true', help='Also build the share edition and run full QC.')
    mode.add_argument('--wave-c', action='store_true', help='Build the full-length C waveform replacement in its own folder.')
    m.add_argument('--replace', action='store_true', help='Explicitly replace existing V2.1 video outputs.')
    c = stages.add_parser('covers', help='Render the three standalone JPEGs, without audio or lyrics.')
    c.add_argument('--out', type=Path, help='Override the default V2.1 output directory.')
    c.add_argument('--proof', action='store_true', help='Also make the thumbnail / crop proof in temp/.')
    c.add_argument('--overview', type=Path, help='Optional path for a three-up JPEG.')
    args = ap.parse_args()
    if args.stage == 'fetch':
        run('fetch.py', *(['--local-formats'] if args.offline else []))
        run('romaji.py', *(['--local'] if args.offline else []))
    elif args.stage == 'mv':
        replace = ['--replace'] if args.replace else []
        if args.wave_c:
            run('wave_trials.py', '--master-c', *replace)
        else:
            action = 'preview' if args.preview else 'all' if args.full else 'master'
            run('v21_release.py', action, *replace)
    else:
        opts = ['--proof'] if args.proof else []
        for flag in ('out','overview'):
            value = getattr(args, flag)
            if value is not None:
                opts.extend(['--'+flag, str(value)])
        run('v21_covers.py', *opts)


if __name__ == '__main__':
    main()
