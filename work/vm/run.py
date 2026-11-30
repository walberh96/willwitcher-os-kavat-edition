#!/usr/bin/env python3
"""Run a command in the machine that start.py keeps: run.py [-u user] 'command' | run.py --picture file"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tests'))
from machine import Channel, Screen, Machine
here = os.path.dirname(os.path.abspath(__file__))
d = open(f'{here}/dir').read().strip()
args = sys.argv[1:]
if args[0] == '--picture':
    Screen(f'{d}/vnc.sock').picture(os.path.abspath(args[1])); sys.exit(0)
user = None
if args[0] == '-u':
    user, args = args[1], args[2:]
cmd = args[0]
if user:
    import shlex
    cmd = f'runuser -u {user} -- env XDG_RUNTIME_DIR=/run/user/$(id -u {user}) WAYLAND_DISPLAY=wayland-1 HOME=/home/{user} sh -c {shlex.quote(cmd)}'
m = Machine.__new__(Machine)
m.agent = Channel(f'{d}/agent.sock', 5)
status, out = m.run(cmd, timeout=int(os.environ.get('T', '60')))
print(out)
m.agent.sock.close()
sys.exit(status)
