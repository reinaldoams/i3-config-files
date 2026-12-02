#!/usr/bin/env python3
"""Add physical keyboard and mouse indicators after the i3status clock."""
import json
import sys

from bar_alignment import align_blocks


def input_device_blocks():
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

    blocks = [dict(name='input_device_separator', full_text='•',
                   color='#ffffff', separator=False,
                   separator_block_width=8)]
    icons = (('keyboard', '󰌌'), ('mouse', '󰍽'))
    blocks.extend(dict(name=f'{kind}_connected',
                       full_text=f' {icon}{" " if kind == "mouse" else ""}',
                       color='#F0C674' if connected[kind] else '#6E6E6E',
                       separator=False, separator_block_width=8)
                   for kind, icon in icons)
    blocks.append(dict(name='input_device_tray_separator', full_text='•',
                       color='#ffffff', separator=False,
                       separator_block_width=8))
    return blocks


def main():
    header_line = sys.stdin.readline()
    if not header_line:
        return
    print(header_line.rstrip(), flush=True)
    opening = sys.stdin.readline()
    if not opening:
        return
    print(opening.rstrip(), flush=True)

    for line in sys.stdin:
        body = line.strip()
        prefix = ',' if body.startswith(',') else ''
        try:
            blocks = json.loads(body.lstrip(','))
            title_position = next((i + 1 for i, block in enumerate(blocks)
                                   if block.get('name') == 'window_title'), 0)
            time_position = next((i + 1 for i, block in enumerate(blocks)
                                  if block.get('name') == 'tztime'
                                  and block.get('instance') == 'time'), title_position)
            input_blocks = input_device_blocks()
            blocks[time_position:time_position] = input_blocks
            print(prefix + json.dumps(align_blocks(blocks), ensure_ascii=False), flush=True)
        except (json.JSONDecodeError, AttributeError):
            print(line, end='', flush=True)


if __name__ == '__main__':
    main()
