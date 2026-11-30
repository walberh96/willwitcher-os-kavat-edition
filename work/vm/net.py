#!/usr/bin/env python3
"""Keep a machine running over a layer of the installed disk, with a network, to try what needs one: net.py"""
import os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tests'))
import machine
from machine import Machine, BOOT_TIMEOUT, over_installed
here = os.path.dirname(os.path.abspath(__file__))
start = subprocess.Popen
def with_network(command, *more, **named):
    # the test machines have no network card: this one is given QEMU's own
    if isinstance(command, list) and '-nic' in command:
        command = list(command)
        command[command.index('-nic') + 1] = 'user,model=virtio-net-pci'
    return start(command, *more, **named)
machine.subprocess.Popen = with_network
folder, settings = over_installed('explore')
m = Machine(**settings)
ok = m.wait_for_agent(BOOT_TIMEOUT)
m.agent.sock.close()
open(f'{here}/dir', 'w').write(m.dir)
print('up' if ok else 'not up', m.dir, flush=True)
try:
    m.proc.wait()
finally:
    m.stop()
