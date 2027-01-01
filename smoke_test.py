"""Run with websocket-client installed. Uses an ephemeral Helium profile and KDE config."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from configparser import ConfigParser
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from urllib.request import urlopen
import websocket

root = Path(__file__).resolve().parent
helium = os.environ.get('HELIUM', '/opt/helium-browser-bin/helium')

class Page(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-Type','text/html')
        self.end_headers()
        self.wfile.write(b"""<!doctype html><style>body{background:white;color:black}</style>
            <a href="/about">Link</a><button type="submit"><span style="color:white">Go</span></button>
            <p id="panel" style="background:#eee;color:#666">Panel</p>""")

def wait(check):
    for _ in range(100):
        if check():
            return
        time.sleep(.1)
    raise AssertionError(f'Timed out checking {check}')

def evaluate(target, expression):
    def find():
        with urlopen(endpoint, timeout=2) as response:
            return next((t for t in json.load(response) if target in t['url']), None)
    wait(find)
    ws = websocket.create_connection(find()['webSocketDebuggerUrl'], suppress_origin=True, timeout=4)
    try:
        ws.send(json.dumps(dict(id=1, method='Runtime.evaluate', params=dict(
            expression=expression, returnByValue=True, awaitPromise=True))))
        while True:
            msg = json.loads(ws.recv())
            if msg.get('id') == 1:
                if 'exceptionDetails' in msg['result']:
                    raise AssertionError(msg['result'])
                return msg['result']['result'].get('value')
    finally:
        ws.close()

with tempfile.TemporaryDirectory() as directory, ThreadingHTTPServer(('127.0.0.1',0), Page) as server:
    tmp = Path(directory)
    profile = tmp/'profile'
    config = tmp/'config'
    config.mkdir()
    source = Path.home()/'.local/share/color-schemes'
    dark = (source/'MaterialYouDark.colors').read_text()
    light = (source/'MaterialYouLight.colors').read_text()
    (config/'kdeglobals').write_text(dark)
    shutil.copytree(source, tmp/'data/color-schemes')
    subprocess.run([sys.executable, root/'install.py', '--profile-root', profile], check=True)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{server.server_port}/'
    proc = subprocess.Popen([helium, '--headless', '--no-first-run', '--disable-gpu',
        '--remote-debugging-port=0', f'--user-data-dir={profile}',
        f'--load-extension={root}/extension', url],
        env=dict(os.environ, XDG_CONFIG_HOME=str(config), XDG_DATA_HOME=str(tmp/'data')))
    try:
        portfile = profile/'DevToolsActivePort'
        wait(portfile.exists)
        endpoint = 'http://127.0.0.1:' + portfile.read_text().splitlines()[0] + '/json/list'
        def expect(scheme):
            wait(lambda: evaluate(url,'document.documentElement.dataset.darkreaderScheme') == scheme)
        def click(selector):
            evaluate('popup.html',f'document.querySelector("{selector}").click()')
        expect('dark')
        evaluate('worker.js','chrome.action.openPopup()')
        wait(lambda: evaluate('popup.html','document.querySelector("#site").checked'))
        click('#site')
        expect(None)
        click('#site')
        expect('dark')
        click('[data-mode=light]')
        expect('dimmed')
        click('[data-mode=auto]')
        expect('dark')
        (config/'kdeglobals').write_text(light)
        expect('dimmed')
        (config/'kdeglobals').write_text(dark)
        expect('dark')
        def rgb(section, key):
            conf = ConfigParser(interpolation=None, strict=False)
            conf.read_string(dark)
            return 'rgb(%d, %d, %d)' % tuple(bytes.fromhex(conf[section][key].strip()[1:]))
        def style(selector, prop):
            return evaluate(url, f'getComputedStyle(document.querySelector("{selector}")).{prop}')
        for selector, prop, section, key in [
                ('body', 'backgroundColor', 'Colors:View', 'BackgroundNormal'),
                ('#panel', 'backgroundColor', 'Colors:Window', 'BackgroundNormal'),
                ('#panel', 'color', 'Colors:Window', 'ForegroundNormal'),
                ('button', 'backgroundColor', 'Colors:Selection', 'BackgroundNormal'),
                ('button span', 'color', 'Colors:Selection', 'ForegroundNormal')]:
            want = rgb(section, key)
            wait(lambda: style(selector, prop) == want)
        original = evaluate(url,'getComputedStyle(document.body).backgroundColor')
        import re
        changed = re.sub(r'(\[Colors:View\][^\[]*?\nBackgroundNormal=)[^\n]+',
                         r'\g<1>#121923', dark)
        (config/'kdeglobals').write_text(changed)
        wait(lambda: evaluate(url,'getComputedStyle(document.body).backgroundColor') == 'rgb(18, 25, 35)')
        print('PASS: KDE color roles, site switch, forced mode, KDE mode and live background', original, '-> #121923')
    finally:
        proc.terminate()
        proc.wait(timeout=10)
        server.shutdown()
