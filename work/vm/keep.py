#!/usr/bin/env python3
"""Keep a machine running over a layer of the installed disk: keep.py [--encrypted]"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tests'))
from machine import Machine, BOOT_TIMEOUT, over_installed
here = os.path.dirname(os.path.abspath(__file__))
if '--again' in sys.argv:
    # the layer that the last run left, as it is
    from machine import ROOT
    settings = {'disk': f'{ROOT}/out/test/explore.qcow2', 'firmware': f'{ROOT}/out/test/explore-firmware.fd'}
else:
    folder, settings = over_installed('explore', encrypted='--encrypted' in sys.argv)
m = Machine(**settings)
if '--menu' in sys.argv:
    # stop GRUB's countdown: up does nothing on the first entry
    import time
    time.sleep(1.5)
    for n in range(8):
        try: m.screen.picture(f'{here}/count-{n}.png')
        except Exception as e: print(e)
        time.sleep(0.4)
    for _ in range(24):
        time.sleep(0.25)
        try: m.screen.press('up')
        except Exception as e: pass
    open(f'{here}/dir', 'w').write(m.dir)
    print('menu', m.dir, flush=True)
if '--film' in sys.argv:
    # a picture every half second while it boots
    import time
    os.makedirs(f'{here}/film', exist_ok=True)
    for n in range(70):
        try: m.screen.picture(f'{here}/film/{n:02}.png')
        except Exception as e: print(e)
        time.sleep(0.5)
ok = m.wait_for_agent(BOOT_TIMEOUT)
m.agent.sock.close()
open(f'{here}/dir', 'w').write(m.dir)
print('up' if ok else 'not up', m.dir, flush=True)
try:
    m.proc.wait()
finally:
    m.stop()
