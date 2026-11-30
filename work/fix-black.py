def edit(path, pairs):
    text = open(path).read()
    for old, new in pairs:
        assert text.count(old) == 1, (path, text.count(old), old[:60])
        text = text.replace(old, new)
    open(path, 'w').write(text)

edit('packages/kavat-boot/PKGBUILD', [
    ('pkgrel=6', 'pkgrel=7'),
    ("source=('00_kavat-unlock' '02_kavat-boot-check' '10_kavat'", "source=('00_kavat-unlock' '02_kavat-boot-check' '03_kavat-background' '10_kavat'"),
    ("            'SKIP' 'SKIP' 'SKIP' 'SKIP' 'SKIP' 'SKIP' 'SKIP' 'SKIP' 'SKIP' 'SKIP')", "            'SKIP' 'SKIP' 'SKIP' 'SKIP' 'SKIP' 'SKIP' 'SKIP' 'SKIP' 'SKIP' 'SKIP' 'SKIP')"),
    ('02_kavat-boot-check 10_kavat 11_kavat-safe-mode \\', '02_kavat-boot-check 03_kavat-background 10_kavat \\\n    11_kavat-safe-mode \\'),
])
edit('themes/boot/grub/theme.txt', [
    ('terminal-left: "9%"\nterminal-top: "15%"\nterminal-width: "82%"\nterminal-height: "70%"',
     'terminal-left: "0"\nterminal-top: "0"\nterminal-width: "100%"\nterminal-height: "100%"'),
])
edit('themes/PKGBUILD', [('pkgrel=6', 'pkgrel=7')])
edit('installer/modules/grubcfg.conf', [
    ('# No "splash" here: Calamares adds it by itself when the system has Plymouth.\nkernel_params: [ "quiet" ]',
     '# No "splash" here: Calamares adds it by itself when the system has Plymouth.\n'
     '# plymouth.use-simpledrm: the loading screen draws on the screen the firmware left, at\n'
     '# once, instead of waiting for the graphics driver, which on some cards takes seconds.\n'
     'kernel_params: [ "quiet", "plymouth.use-simpledrm" ]'),
])
edit('installer/PKGBUILD', [('pkgrel=7', 'pkgrel=8')])
edit('tests/startup.py', [
    ("        _, output = machine.run('grep -c \"^greeter-session=kavat-greeter\" /etc/lightdm/lightdm.conf')\n",
     "        _, output = machine.run('grep -c plymouth.use-simpledrm /proc/cmdline; grep -c \"^  background_image\" /boot/grub/grub.cfg')\n"
     "        checks.report(output.split() == ['1', '1'],\n"
     "                      'nothing waits for the graphics driver: GRUB keeps the picture up and the loading screen draws at once', output)\n"
     "        _, output = machine.run('grep -c \"^greeter-session=kavat-greeter\" /etc/lightdm/lightdm.conf')\n"),
])
print('done')
