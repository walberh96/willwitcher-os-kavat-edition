#!/usr/bin/env python3
"""Set a preference of the browser while it is closed: pref.py <dotted.name> <json value>"""
import json
import os
import sys

path = os.path.expanduser('~/.config/kavat-browser/Default/Preferences')
os.makedirs(os.path.dirname(path), exist_ok=True)
try:
    settings = json.load(open(path))
except (OSError, ValueError):
    settings = {}
at = settings
names = sys.argv[1].split('.')
for name in names[:-1]:
    at = at.setdefault(name, {})
at[names[-1]] = json.loads(sys.argv[2])
json.dump(settings, open(path, 'w'))
print(sys.argv[1], '=', at[names[-1]])
