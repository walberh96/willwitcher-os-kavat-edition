#!/usr/bin/env python3
"""Keep a machine running to try things in: boots the ISO given (or a disk with --disk)."""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tests'))
from machine import Machine, BOOT_TIMEOUT
here = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
m = Machine(disk=args[1]) if args[0] == '--disk' else Machine(iso=args[0])
ok = m.wait_for_agent(BOOT_TIMEOUT)
m.agent.sock.close()
open(f'{here}/dir', 'w').write(m.dir)
print('up' if ok else 'not up', m.dir, flush=True)
try:
    m.proc.wait()
finally:
    m.stop()
