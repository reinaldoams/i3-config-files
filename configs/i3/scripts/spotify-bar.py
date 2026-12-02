#!/usr/bin/env python3
"""Add the current Spotify song and artist to an existing i3status pipeline."""
import json
import subprocess
import sys
import time
from bar_alignment import align_blocks

DEST = 'org.mpris.MediaPlayer2.spotify'
PATH = '/org/mpris/MediaPlayer2'
_last_title = []
_last_title_time = 0.0
FAILURE_GRACE = 5.0


def song_title():
    global _last_title, _last_title_time
    try:
        result = subprocess.run(
            ['busctl', '--user', '--json=short', 'get-property', DEST, PATH,
             'org.mpris.MediaPlayer2.Player', 'Metadata'],
            capture_output=True, text=True, timeout=2)
        if result.returncode:
            return cached_title()
        _last_title_time = time.monotonic()
        metadata = json.loads(result.stdout)['data']
        title = metadata.get('xesam:title', {}).get('data', '')
        if not isinstance(title, str) or not title:
            _last_title = []
            return []
        artists = metadata.get('xesam:artist', {}).get('data', [])
        if isinstance(artists, list):
            artist = ', '.join(a for a in artists if isinstance(a, str) and a)
        else:
            artist = artists if isinstance(artists, str) else ''
        title = ' ' + (f'{title} - {artist}' if artist else title)
        _last_title = [dict(name='spotify_title', full_text=title,
                     short_text=title,
                     color='#aaaaaa', separator=False, separator_block_width=8)]
        return _last_title
    except (OSError, subprocess.TimeoutExpired, ValueError, KeyError, TypeError):
        return cached_title()


def cached_title():
    return _last_title if time.monotonic() - _last_title_time <= FAILURE_GRACE else []


def main():
    try:
        header_line = sys.stdin.readline()
        if not header_line:
            return
        header = json.loads(header_line)
        header['click_events'] = False
        print(json.dumps(header), flush=True)
        print(sys.stdin.readline().rstrip(), flush=True)
        for line in sys.stdin:
            body = line.strip()
            prefix = ',' if body.startswith(',') else ''
            try:
                blocks = json.loads(body.lstrip(','))
                for block in blocks:
                    if block.get('name') == 'window_title':
                        for field in ('full_text', 'short_text'):
                            if block.get(field):
                                block[field] += ' '
                title_position = next((i + 1 for i, block in enumerate(blocks)
                                       if block.get('name') == 'window_title'), 0)
                spotify_blocks = song_title()
                blocks[title_position:title_position] = spotify_blocks
                print(prefix + json.dumps(align_blocks(blocks), ensure_ascii=False), flush=True)
            except json.JSONDecodeError:
                print(line, end='', flush=True)
    except BrokenPipeError:
        pass


if __name__ == '__main__':
    main()
