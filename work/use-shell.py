"""Puts the fork of Noctalia, kavat-shell, in the ISO, and a check of it in the tests."""


def edit(path, pairs):
    text = open(path).read()
    for old, new in pairs:
        assert text.count(old) == 1, (path, text.count(old), old[:60])
        text = text.replace(old, new)
    open(path, 'w').write(text)


edit('iso/packages.x86_64', [
    ("# Desktop: Hyprland and Noctalia as Arch ships them, with the configuration from [kavat].\n",
     "# Desktop: Hyprland as Arch ships it, and kavat-shell, the system's fork of Noctalia, with\n"
     "# the configuration from [kavat].\n"),
    ("hyprland\nnoctalia\nkavat-hyprland\n", "hyprland\nkavat-shell\nkavat-hyprland\n"),
])
edit('packages/kavat-hyprland/PKGBUILD', [
    ("depends=('hyprland' 'noctalia' 'kavat-theme'", "depends=('hyprland' 'kavat-shell' 'kavat-theme'"),
    ("pkgrel=4", "pkgrel=5"),
])
edit('tests/theme.py', [
    ("        dark = light_at(BAR)\n        checks.report(dark < 60, \"the shell's bar is dark on the screen\"",
     "        status, output = machine.run('pacman -Qq kavat-shell && ! grep -a -c -E \"noctalia.dev/ping|telemetry_enabled\" /usr/bin/noctalia')\n"
     "        checks.report(status == 0, \"the shell is the system's fork, with nothing in it to send a ping\", output)\n"
     "        dark = light_at(BAR)\n        checks.report(dark < 60, \"the shell's bar is dark on the screen\""),
])
print('done')
