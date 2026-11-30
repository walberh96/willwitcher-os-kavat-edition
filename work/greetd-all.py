"""greetd takes LightDM's place everywhere: installer, ISO, tests and documents."""
import os
import re


def edit(path, pairs):
    text = open(path).read()
    for old, new in pairs:
        assert text.count(old) >= 1, (path, old[:70])
        text = text.replace(old, new)
    open(path, 'w').write(text)


def between(path, start, end):
    text = open(path).read()
    assert text.count(start) == 1, (path, start[:60])
    at = text.index(start)
    return text[at:text.index(end, at)]


# installer: greetd is told what to show by kavat-greeter's own settings file, so the
# installer has nothing to set up, only the service to enable
edit('installer/settings.conf', [('  - displaymanager\n', '')])
os.remove('installer/modules/displaymanager.conf')
edit('installer/modules/services-systemd.conf', [('    - name: "lightdm.service"', '    - name: "greetd.service"')])
edit('installer/PKGBUILD', [('pkgrel=8', 'pkgrel=9')])

edit('iso/packages.x86_64', [
    ("# Login screen of the installed system: LightDM with the system's own greeter, which draws\n"
     "# on an X server. The live session does not use it.\nlightdm\nkavat-greeter\nxorg-server\n",
     "# Login screen of the installed system: greetd, with the system's own greeter, which draws\n"
     "# its page on Wayland. The live session does not use it.\nkavat-greeter\n"),
])

# tests
for test in ('tests/install.py', 'tests/snapshots.py', 'tests/startup.py'):
    edit(test, [('systemctl is-active lightdm', 'systemctl is-active greetd')])
edit('tests/machine.py', [("'pgrep -u lightdm -f kavat-greeter'", "'pgrep -u greeter -f kavat-greeter'")])
edit('tests/startup.py', [
    ("""        _, output = machine.run('grep -c "^greeter-session=kavat-greeter" /etc/lightdm/lightdm.conf')
        checks.report(output == '1', "LightDM shows the system's own login screen", output)""",
     """        _, output = machine.run('grep -c kavat-greeter /etc/greetd/config.toml; pgrep -c -x Xorg; pgrep -c -u greeter -x Xwayland')
        checks.report(output.split() == ['1', '0', '0'], "greetd shows the system's own login screen, and no X server runs for it", output)"""),
])
edit('greeter/page/greeter.js', [
    ('asked: false,     // LightDM is waiting for the password', 'asked: false,     // greetd is waiting for the password'),
    ('typed: null,      // a password entered before LightDM asked for it', 'typed: null,      // a password entered before greetd asked for it'),
])
edit('.gitignore', [('greeter/web-greeter/\n', '')])

# documents
design = 'docs/DESIGN.md'
edit(design, [
    ('- `greeter/`: `kavat-greeter`, the fork of web-greeter, and the login page.', '- `greeter/`: `kavat-greeter`, the login screen: its program and its page.'),
    ('LightDM with web-greeter shows its own theme in HTML/CSS/JS that reads the same tokens as the desktop, so the login changes color when you change theme.',
     'greetd with `kavat-greeter` shows a page in HTML/CSS/JS that reads the same tokens as the desktop, so the login changes color when you change theme.'),
    (between(design, 'Decided: LightDM + web-greeter with its own theme.', '## Desktop'),
     '''Decided on 14 November 2026: greetd, with the system's own greeter drawing its page on Wayland. It takes the place of LightDM with web-greeter, the first decision, which worked but started an X server only to show the login. The page is the same one.

**How it is built.** Since phase 3, and tested in a virtual machine with `tests/startup.py`:

- **greetd** asks for the password and starts the session. What it shows to log in is a small Hyprland session of its own, as its own user, with nothing in it but the login page; when someone logs in, that session ends and theirs starts. No X server runs at any point.
- **`kavat-greeter`** is the system's own program, in `greeter/`: a couple of hundred lines of Python on Arch's Qt that show the page on every screen and stand between the page and greetd. The page can read files of this machine and nothing else.
- **The page** is HTML, CSS and JavaScript, in `greeter/page/`: clock, avatar and password. Session, keyboard, suspend, reboot and shut down appear when you move the mouse down to the bottom edge. With several users, the others appear as small avatars. On the machine's other screens only the clock appears. The text is in English; the clock and the date follow the system format. It offers two keyboards, `us` and `es`.
- **It follows the system theme**: it reads the colors, the corners and the fonts that `kavat-theme boot` leaves, and uses the same background as the menu and the loading screen.
- **Left for later**: the network status and the pending updates, which need `kavatd`; each user's own theme; and the screen lock with hyprlock with this same design.

'''),
    ('| Login & lock | Background, clock, users, login language, lock timings | The web-greeter fork already planned |',
     '| Login & lock | Background, clock, users, login language, lock timings | `kavat-greeter`, already there |'),
    ('| Login | LightDM + web-greeter | `kavat-greeter` (fork + theme) |', '| Login | greetd | `kavat-greeter` (program + page) |'),
    ('| Login | LightDM + web-greeter with its own theme |', '| Login | greetd with the system\'s own greeter, on Wayland |'),
    (' Between the loading screen and the login there is an instant of black, that of the X server starting.',
     ' Between the loading screen and the login, the login\'s own small session starts; how that instant looks on the PC has to be seen.'),
])
edit('README.md', [
    ('**Login.** LightDM with its own theme, over your blurred wallpaper.', '**Login.** greetd with the system\'s own page, over your blurred wallpaper.'),
    ('- **LightDM + web-greeter**, with a login screen', '- **greetd + `kavat-greeter`**, with a login screen'),
    ('| `greeter/` | `kavat-greeter`, the web-greeter fork, and the login screen\'s page | 3 |', '| `greeter/` | `kavat-greeter`, the login screen: its program and its page | 3 |'),
    ('the login screen is `kavat-greeter`, a fork of web-greeter that runs on Arch\'s own Python and Qt.',
     'the login screen is `kavat-greeter`, the system\'s own page behind greetd, drawn on Wayland with no X server.'),
])
edit('CLAUDE.md', [
    (between('CLAUDE.md', '`kavat-greeter`, the login screen, is in `greeter/`:', '\n\nArch\'s repositories'),
     '`kavat-greeter`, the login screen, is in `greeter/`: `greeter.py` is its program, which greetd starts inside a small Hyprland session (`hyprland.lua`), and `page/` is the web page it shows. That page can be opened in a browser, where it stands in for the program itself with a made-up user whose password is `kavat`.'),
])
edit('docs/mockup/index.html', [('LightDM · web-greeter · hyprlock', 'greetd · kavat-greeter · hyprlock')])
edit('docs/img/architecture.html', [('LightDM + web-greeter · Calamares', 'greetd + kavat-greeter · Calamares')])
edit('docs/img/roadmap.html', [('optional encryption and LightDM.', 'optional encryption and a login screen.')])
left = []
for folder, _, files in os.walk('.'):
    if any(part in folder for part in ('.git', 'vendor', 'out', 'work', 'target', 'web-greeter')):
        continue
    for name in files:
        path = os.path.join(folder, name)
        try:
            text = open(path, encoding='utf-8').read()
        except (UnicodeDecodeError, OSError):
            continue
        for line in text.splitlines():
            if re.search(r'lightdm|LightDM|web-greeter|xorg-server', line):
                left.append(f'{path}: {line[:110]}')
print('\n'.join(left) or 'nothing left')
