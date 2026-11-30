import sys
sys.path.insert(0, '../../tests')
from machine import Screen
print(Screen(open('dir').read().strip()+'/vnc.sock').pixel(1500,160))
