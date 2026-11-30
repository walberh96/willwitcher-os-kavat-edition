#!/usr/bin/env python3
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tests'))
from machine import Screen
here = os.path.dirname(os.path.abspath(__file__))
Screen(open(f'{here}/dir').read().strip() + '/vnc.sock').click(int(sys.argv[1]), int(sys.argv[2]))
