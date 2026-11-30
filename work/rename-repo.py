#!/usr/bin/env python3
"""One-off: the shell is Kavat Shell everywhere in the repository's code. Run from the root."""
import os
import subprocess


def edit(path, pairs):
    text = open(path).read()
    for old, new in pairs:
        assert old in text, (path, old[:70])
        text = text.replace(old, new)
    open(path, 'w').write(text)


edit('packages/kavat-hyprland/hyprland.lua', [
    ('hl.exec_cmd("noctalia --daemon")', 'hl.exec_cmd("kavat-shell --daemon")'),
    ('"noctalia msg ', '"kavat-shell msg '),
])
edit('packages/kavat-hyprland/PKGBUILD', [('pkgrel=8', 'pkgrel=9')])
edit('packages/kavat-boot/kavat-session', [('$XDG_CONFIG_HOME/noctalia', '$XDG_CONFIG_HOME/kavat-shell')])

subprocess.run(['git', 'mv', 'themes/templates/noctalia', 'themes/templates/shell'], check=True)
edit('themes/templates/shell/template.toml', [
    ('# Noctalia, the shell: its palette, its mode, its corners and its font.', '# Kavat Shell: its palette, its mode, its corners and its font.'),
    ('# Noctalia has no system-wide file,', '# The shell has no system-wide file,'),
    ('reload = [["noctalia", "msg", "config-reload"]]', 'reload = [["kavat-shell", "msg", "config-reload"]]'),
    ('link = "config:noctalia/kavat-theme.toml"', 'link = "config:kavat-shell/kavat-theme.toml"'),
    ('link = "config:noctalia/palettes/Kavat.json"', 'link = "config:kavat-shell/palettes/Kavat.json"'),
])
edit('themes/templates/shell/kavat-theme.toml', [
    ('location = "/usr/share/kavat/noctalia-plugins"', 'location = "/usr/share/kavat/shell-plugins"'),
])
edit('themes/engine/apply.rs', [('"noctalia/palettes/Kavat.json"', '"kavat-shell/palettes/Kavat.json"')])
edit('themes/PKGBUILD', [('pkgrel=14', 'pkgrel=15')])

edit('packages/kavat-settings/PKGBUILD', [
    ('/usr/share/kavat/noctalia-plugins', '/usr/share/kavat/shell-plugins'),
    ('pkgrel=1', 'pkgrel=2'),
])

edit('tests/install.py', [("'pgrep -u live -x noctalia'", "'pgrep -u live -x kavat-shell'")])
edit('tests/machine.py', [
    ("and Noctalia up and drawing", "and the shell up and drawing"),
    ("('Noctalia runs', f'pgrep -u {user} -x noctalia')", "('the shell runs', f'pgrep -u {user} -x kavat-shell')"),
    ("('Noctalia has drawn on the screen', f'{hyprctl} layers | grep -i noctalia')", "('the shell has drawn on the screen', f'{hyprctl} layers | grep -i kavat-shell')"),
])
edit('tests/theme.py', [
    ("pgrep -x noctalia;", "pgrep -x kavat-shell;"),
    ("user('noctalia msg ", "user('kavat-shell msg "),
    ("""machine.run('pacman -Qq kavat-shell && ! grep -a -c -E "noctalia.dev/ping|telemetry_enabled" /usr/bin/noctalia')""",
     """machine.run('pacman -Qq kavat-shell && ! grep -a -c -E "noctalia.dev/ping|telemetry_enabled" /usr/bin/kavat-shell')"""),
])
for path in ('tests/settings.py', 'tests/notes.py', 'tests/files.py', 'tests/find.py', 'tests/editor.py'):
    text = open(path).read()
    if 'noctalia' in text:
        open(path, 'w').write(text.replace('noctalia msg', 'kavat-shell msg').replace('.config/noctalia/', '.config/kavat-shell/'))
print(subprocess.run(['git', 'grep', '-n', '-i', 'noctalia', '--', 'tests', 'packages/kavat-hyprland', 'packages/kavat-boot',
                      'themes', 'packages/kavat-settings', 'iso'], capture_output=True, text=True).stdout)
