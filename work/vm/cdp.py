#!/usr/bin/env python3
"""Run a line of JavaScript in one of the browser's targets, through its debugging door.

usage: cdp.py <part of the target's address> <expression>     (run inside the machine)
The browser has to have been started with --remote-debugging-port=9222 --remote-allow-origins=*
"""
import base64
import json
import os
import socket
import struct
import sys
import urllib.request

wanted, expression = sys.argv[1], sys.argv[2]
targets = json.load(urllib.request.urlopen('http://127.0.0.1:9222/json/list'))
target = next(t for t in targets if wanted in t['url'])
path = target['webSocketDebuggerUrl'].split('9222', 1)[1]
sock = socket.create_connection(('127.0.0.1', 9222))
key = base64.b64encode(os.urandom(16)).decode()
sock.sendall(f'GET {path} HTTP/1.1\r\nHost: 127.0.0.1:9222\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n'
             f'Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n'.encode())
while b'\r\n\r\n' not in sock.recv(4096):
    pass


def send(message):
    data = json.dumps(message).encode()
    mask = os.urandom(4)
    head = bytes([0x81]) + (bytes([0x80 | len(data)]) if len(data) < 126 else bytes([0x80 | 126]) + struct.pack('>H', len(data)))
    sock.sendall(head + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))


def receive():
    head = sock.recv(2)
    length = head[1] & 0x7f
    if length == 126:
        length = struct.unpack('>H', sock.recv(2))[0]
    elif length == 127:
        length = struct.unpack('>Q', sock.recv(8))[0]
    data = b''
    while len(data) < length:
        data += sock.recv(length - len(data))
    return json.loads(data)


send({'id': 1, 'method': 'Runtime.evaluate', 'params': {'expression': expression, 'awaitPromise': True, 'returnByValue': True}})
while True:
    answer = receive()
    if answer.get('id') == 1:
        print(json.dumps(answer.get('result', answer))[:1500])
        break
