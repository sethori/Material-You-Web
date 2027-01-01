#!/usr/bin/python3
"""One-way native messaging host. Only publishes validated KDE colors."""
from configparser import ConfigParser, Error
import json
import os
from pathlib import Path
import re
import select
import struct
import sys

home = Path.home()
active = Path(os.getenv('XDG_CONFIG_HOME', home/'.config'))/'kdeglobals'
schemes = Path(os.getenv('XDG_DATA_HOME', home/'.local/share'))/'color-schemes'
files = [active, schemes/'MaterialYouDark.colors', schemes/'MaterialYouLight.colors']

def color(raw):
    if re.fullmatch('#[0-9a-fA-F]{6}', raw):
        return raw.lower()
    if re.fullmatch(r'\d{1,3},\d{1,3},\d{1,3}', raw):
        return '#' + bytes(map(int, raw.split(','))).hex()
    raise ValueError('Invalid KDE color')

def palette(path):
    conf = ConfigParser(interpolation=None, strict=False)
    conf.read(path)
    view = conf['Colors:View']
    window = conf['Colors:Window']
    selection = conf['Colors:Selection']
    return dict(bg=color(view['BackgroundNormal']), text=color(view['ForegroundNormal']),
                surface=color(window['BackgroundNormal']),
                high=color(conf['Colors:Button']['BackgroundNormal']),
                highest=color(window['BackgroundAlternate']),
                muted=color(window['ForegroundNormal']), outline=color(view['ForegroundInactive']),
                link=color(view['ForegroundLink']),
                visited=color(view['ForegroundVisited']), accent=color(selection['BackgroundNormal']),
                onAccent=color(selection['ForegroundNormal']))

def luminance(hexcolor):
    r, g, b = bytes.fromhex(hexcolor[1:])
    return .2126*r + .7152*g + .0722*b

def read():
    current = palette(active)
    mode = 'dark' if luminance(current['bg']) < luminance(current['text']) else 'light'
    result = {'mode': mode, mode: current}
    other = 'light' if mode == 'dark' else 'dark'
    try:
        result[other] = palette(files[1 if other == 'dark' else 2])
    except (KeyError, Error, ValueError, OSError):
        pass
    return result

def watch():
    previous = None
    while True:
        try:
            stamp = tuple(p.stat().st_mtime_ns if p.exists() else None for p in files)
            if previous != stamp:
                message = json.dumps(read()).encode()
                sys.stdout.buffer.write(struct.pack('=I', len(message)) + message)
                sys.stdout.buffer.flush()
                previous = stamp
        except BrokenPipeError:
            return
        except (KeyError, Error, ValueError, OSError):
            pass  # KDE may be midway through a write. Retry on the next tick.
        if select.select([sys.stdin], [], [], 2)[0]:
            return  # Browser disconnected. This host takes no input.

if __name__ == '__main__':
    watch()
