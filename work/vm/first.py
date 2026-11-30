#!/usr/bin/env python3
"""Keep a machine running from the disk live.py installed on, with its firmware settings: first.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tests'))
from machine import Machine, BOOT_TIMEOUT
here = os.path.dirname(os.path.abspath(__file__))
m = Machine(disk=f'{here}/live-disk.qcow2', firmware=f'{here}/first-vars.fd')
ok = m.wait_for_agent(BOOT_TIMEOUT)
m.agent.sock.close()
open(f'{here}/dir', 'w').write(m.dir)
print('up' if ok else 'not up', m.dir, flush=True)
try:
    m.proc.wait()
finally:
    m.stop()
