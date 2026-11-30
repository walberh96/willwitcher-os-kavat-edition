p = 'tests/startup.py'
s = open(p).read()
old = [line for line in s.splitlines() if 'sed -n -E' in line][0]
new = '''        _, output = machine.run("sed -n -E \\"s/^ *(menuentry|submenu) '([^']*)'.*/\\\\2/p\\" /boot/grub/grub.cfg")'''
s = s.replace(old, new)
open(p, 'w').write(s)
p = 'themes/PKGBUILD'
s = open(p).read()
old = "depends=('gcc-libs' 'inter-font' 'ttf-jetbrains-mono' 'librsvg' 'fontconfig' 'polkit')"
new = "depends=('gcc-libs' 'inter-font' 'ttf-jetbrains-mono' 'librsvg' 'fontconfig' 'polkit'\n         'dconf' 'gsettings-desktop-schemas')"
assert old in s
s = s.replace(old, new)
old = '''# the two fonts the default theme names, and what makes the pictures and finds the fonts
# for the boot menu and the loading screen'''
new = '''# the two fonts the default theme names; what makes the pictures and finds the fonts for
# the boot menu and the loading screen; and where GTK apps, and the others that ask the
# desktop, read whether the theme is light or dark'''
assert old in s
s = s.replace(old, new)
s = s.replace('pkgrel=2', 'pkgrel=3')
open(p, 'w').write(s)
