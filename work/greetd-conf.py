def edit(path, pairs):
    text = open(path).read()
    for old, new in pairs:
        assert text.count(old) == 1, (path, old[:60])
        text = text.replace(old, new)
    open(path, 'w').write(text)
edit('greeter/PKGBUILD', [
    ("backup=('etc/greetd/config.toml')\n", ''),
    ("source=('greeter.py' 'kavat-greeter' 'greetd.toml' 'hyprland.lua')\nsha256sums=('SKIP' 'SKIP' 'SKIP' 'SKIP')",
     "source=('greeter.py' 'kavat-greeter' 'greetd.toml' 'greetd.conf' 'hyprland.lua')\nsha256sums=('SKIP' 'SKIP' 'SKIP' 'SKIP' 'SKIP')"),
    ('  install -Dm644 greetd.toml "$pkgdir/etc/greetd/config.toml"\n',
     '  install -Dm644 greetd.toml "$pkgdir/usr/share/kavat-greeter/greetd.toml"\n'
     '  install -Dm644 greetd.conf "$pkgdir/usr/lib/systemd/system/greetd.service.d/kavat-greeter.conf"\n'),
])
edit('tests/startup.py', [("grep -c kavat-greeter /etc/greetd/config.toml;", "systemctl show greetd -p ExecStart | grep -c kavat-greeter;")])
