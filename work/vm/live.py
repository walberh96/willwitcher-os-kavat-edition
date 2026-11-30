#!/usr/bin/env python3
"""Keep a machine running from the copy of the ISO in this folder, with an empty disk: live.py"""
import os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tests'))
from machine import Machine, BOOT_TIMEOUT
here = os.path.dirname(os.path.abspath(__file__))
disk = f'{here}/live-disk.qcow2'
if os.path.exists(disk): os.remove(disk)
subprocess.run(['qemu-img', 'create', '-q', '-f', 'qcow2', disk, '60G'], check=True)
m = Machine(iso=f'{here}/live.iso', disk=disk)
ok = m.wait_for_agent(BOOT_TIMEOUT)
m.agent.sock.close()
open(f'{here}/dir', 'w').write(m.dir)
print('up' if ok else 'not up', m.dir, flush=True)
try:
    m.proc.wait()
finally:
    m.stop()
