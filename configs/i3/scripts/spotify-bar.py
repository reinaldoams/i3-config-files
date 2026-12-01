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


def input_device_blocks():
    """Show whether a physical keyboard and mouse are currently present."""
    connected = {'keyboard': False, 'mouse': False}
    try:
        with open('/proc/bus/input/devices', encoding='utf-8') as devices:
            for device in devices.read().split('\n\n'):
                bus = next((line.split('Bus=', 1)[1].split()[0]
                            for line in device.splitlines()
                            if line.startswith('I: Bus=')), '')
                name = next((line.split('Name="', 1)[1].rsplit('"', 1)[0]
                             for line in device.splitlines()
                             if line.startswith('N: Name="')), '').lower()
                handlers = next((line.split('Handlers=', 1)[1].split()
                                 for line in device.splitlines()
                                 if line.startswith('H: Handlers=')), [])
                if bus not in {'0003', '0005'} or any(
                        word in name for word in (
                            'controller', 'gamepad', 'consumer control')):
                    continue
                if ('kbd' in handlers and 'keyboard' in name
                        and 'mouse' not in name and 'viper' not in name):
                    connected['keyboard'] = True
                if (any(handler.startswith('mouse') for handler in handlers)
                        and 'keyboard' not in name):
                    connected['mouse'] = True
    except OSError:
        pass

    icons = (('keyboard', '󰌌'), ('mouse', '󰍽'))
    blocks = [dict(name=f'{kind}_connected',
                   full_text=f' {icon}{" " if kind == "mouse" else ""}',
                   color='#50FA7B' if connected[kind] else '#6E6E6E',
                   separator=False, separator_block_width=8)
              for kind, icon in icons]
    blocks.append(dict(name='input_device_separator', full_text='•',
                       color='#ffffff', separator=False,
                       separator_block_width=8))
    return blocks


def main():
    process = subprocess.Popen(sys.argv[1], shell=True, stdout=subprocess.PIPE,
                               text=True, bufsize=1)
    try:
        header = json.loads(process.stdout.readline())
        header['click_events'] = False
        print(json.dumps(header), flush=True)
        print(process.stdout.readline().rstrip(), flush=True)
        for line in process.stdout:
            body = line.strip()
            prefix = ',' if body.startswith(',') else ''
            try:
                blocks = json.loads(body.lstrip(','))
                for block in blocks:
                    if block.get('name') == 'window_title':
                        for field in ('full_text', 'short_text'):
                            if block.get(field):
                                block[field] += ' '
                position = next((i + 1 for i, block in enumerate(blocks)
                                 if block.get('name') == 'window_title'), 0)
                blocks[position:position] = input_device_blocks() + song_title()
                print(prefix + json.dumps(align_blocks(blocks), ensure_ascii=False), flush=True)
            except json.JSONDecodeError:
                print(line, end='', flush=True)
    except BrokenPipeError:
        pass
    finally:
        process.terminate()
        process.wait()


if __name__ == '__main__':
    main()
