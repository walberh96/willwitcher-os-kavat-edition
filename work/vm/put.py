#!/usr/bin/env python3
"""Copy files into the machine that start.py keeps: put.py file... remote-folder"""
import base64, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tests'))
from machine import Channel
here = os.path.dirname(os.path.abspath(__file__))
d = open(f'{here}/dir').read().strip()
agent = Channel(f'{d}/agent.sock', 5)
*files, folder = sys.argv[1:]
for path in files:
    handle = agent.ask('guest-file-open', path=f'{folder}/{os.path.basename(path)}', mode='w')
    with open(path, 'rb') as f:
        while chunk := f.read(1 << 20):
            agent.ask('guest-file-write', handle=handle, **{'buf-b64': base64.b64encode(chunk).decode()})
    agent.ask('guest-file-close', handle=handle)
    print('put', os.path.basename(path))
agent.sock.close()
