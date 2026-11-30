#!/usr/bin/env python3
"""Boot a layer over the installed disk, run the commands given, print their output, switch off."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tests'))
from machine import Machine, BOOT_TIMEOUT, over_installed
folder, settings = over_installed('once')
m = Machine(**settings)
try:
    assert m.wait_for_agent(BOOT_TIMEOUT)
    for c in sys.argv[1:]:
        print(m.run(c)[1])
finally:
    m.stop()
    os.remove(settings['disk']); os.remove(settings['firmware'])
