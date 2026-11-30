#!/usr/bin/env python3
"""Keys for the machine keep.py keeps: keys.py login | press k k | type text"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tests'))
from machine import Channel, Screen, Machine, log_in
here = os.path.dirname(os.path.abspath(__file__))
d = open(f'{here}/dir').read().strip()
m = Machine.__new__(Machine)
m.agent = Channel(f'{d}/agent.sock', 5); m.screen = Screen(f'{d}/vnc.sock'); m.dir = d
a = sys.argv[1:]
if a[0] == 'login': log_in(m, 'kavat-123')
elif a[0] == 'press': m.screen.press(*a[1:])
elif a[0] == 'type': m.screen.type(a[1])
