#!/usr/bin/env python3
'''
Instinct PC Bridge
==================

A tiny local HTTP server that lets your Instinct agent run commands on this
computer while you keep the window open.

* Listens on 127.0.0.1 only. Nothing is exposed until you also start a tunnel.
* Every command is printed in the window and appended to commands.log.
* The access token is generated once, stored in token.txt, and never leaves
  this folder. Do not commit token.txt anywhere.

Run:  python agent_bridge.py
'''

import datetime
import json
import os
import secrets
import subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST = '127.0.0.1'
PORT = 8787
TIMEOUT = 120

BASE = os.path.dirname(os.path.abspath(__file__))
TOKEN_FILE = os.path.join(BASE, 'token.txt')
LOG_FILE = os.path.join(BASE, 'commands.log')


def load_token():
    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, 'r', encoding='utf-8') as fh:
            token = fh.read().strip()
        if token:
            return token
    token = secrets.token_urlsafe(24)
    with open(TOKEN_FILE, 'w', encoding='utf-8') as fh:
        fh.write(token)
    return token


TOKEN = load_token()


def log(line):
    stamp = datetime.datetime.now().strftime('%H:%M:%S')
    text = '[' + stamp + '] ' + line
    try:
        print(text, flush=True)
    except Exception:
        pass
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as fh:
            fh.write(text + '\n')
    except Exception:
        pass


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _authorised(self):
        return self.headers.get('X-Token', '') == TOKEN

    def do_GET(self):
        if not self._authorised():
            return self._send(401, {'error': 'bad token'})
        return self._send(200, {'ok': True, 'host': os.environ.get('COMPUTERNAME', '')})

    def do_POST(self):
        if not self._authorised():
            return self._send(401, {'error': 'bad token'})
        length = int(self.headers.get('Content-Length', '0'))
        try:
            data = json.loads(self.rfile.read(length) or b'{}')
        except Exception:
            return self._send(400, {'error': 'bad json'})
        cmd = data.get('cmd', '')
        cwd = data.get('cwd') or os.path.expanduser('~')
        if not cmd:
            return self._send(400, {'error': 'no cmd'})
        log('RUN  ' + cmd.replace('\n', ' ; ')[:500])
        try:
            proc = subprocess.run(
                cmd, shell=True, cwd=cwd, timeout=TIMEOUT,
                capture_output=True, text=True, errors='replace',
                stdin=subprocess.DEVNULL,
            )
            log('DONE rc=' + str(proc.returncode))
            return self._send(200, {
                'rc': proc.returncode,
                'out': proc.stdout[-20000:],
                'err': proc.stderr[-8000:],
            })
        except subprocess.TimeoutExpired:
            log('TIMEOUT')
            return self._send(200, {'rc': None, 'out': '', 'err': 'timeout after ' + str(TIMEOUT) + 's'})
        except Exception as exc:
            log('ERROR ' + str(exc))
            return self._send(200, {'rc': None, 'out': '', 'err': str(exc)})

    def log_message(self, *args):
        pass


def main():
    print('Instinct PC Bridge')
    print('Listening on http://' + HOST + ':' + str(PORT))
    print('Token (keep it secret): ' + TOKEN)
    print('Every command will be printed here and saved to commands.log')
    print('Press Ctrl+C or close this window to stop.')
    print('')
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()


if __name__ == '__main__':
    main()
