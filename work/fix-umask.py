"""The fixes for files left readable only by root after an encrypted installation."""


def edit(path, pairs):
    text = open(path).read()
    for old, new in pairs:
        assert text.count(old) == 1, (path, text.count(old), old[:60])
        text = text.replace(old, new)
    open(path, 'w').write(text)


# The installer: the keys are written so that only root reads them, and then the rest of
# the installation goes back to writing files as usual.
edit('installer/luks-keys/main.py', [
    ("    os.umask(0o077)\n    try:\n",
     "    # Only root may read the keys. Calamares runs every step in one process, so the\n"
     "    # steps after this one get back the usual permissions for what they write.\n"
     "    usual = os.umask(0o077)\n    try:\n"),
    ("                f'{error.cmd[0]} failed: {error.stderr.decode(errors=\"replace\")}')\n    return None\n",
     "                f'{error.cmd[0]} failed: {error.stderr.decode(errors=\"replace\")}')\n"
     "    finally:\n        os.umask(usual)\n    return None\n"),
])
edit('installer/PKGBUILD', [('pkgrel=5', 'pkgrel=6')])

# The engine: what it makes for the screens before the desktop is for everyone to read,
# whatever the permissions of whoever runs it.
edit('themes/engine/apply.rs', [
    ('''    for (link, place) in &plan.links {
        let target = current.join(place);''',
     '''    if paths.system {
        // The login screen runs as its own user: it has to be able to read these, whatever
        // permissions the one who ran this gives to new files.
        fn open(path: &Path) {
            use std::os::unix::fs::PermissionsExt;
            let Ok(found) = fs::symlink_metadata(path) else { return };
            if found.is_dir() {
                let _ = fs::set_permissions(path, fs::Permissions::from_mode(0o755));
                for entry in fs::read_dir(path).into_iter().flatten().filter_map(Result::ok) {
                    open(&entry.path());
                }
            } else if found.is_file() {
                let _ = fs::set_permissions(path, fs::Permissions::from_mode(0o644));
            }
        }
        if let Some(parent) = paths.state.parent() {
            use std::os::unix::fs::PermissionsExt;
            let _ = fs::set_permissions(parent, fs::Permissions::from_mode(0o755));
        }
        open(&paths.state);
    }

    for (link, place) in &plan.links {
        let target = current.join(place);'''),
])
for script in ('themes/boot/grub/install', 'themes/boot/plymouth/install'):
    edit(script, [('set -eu\n', 'set -eu\n# what is made here is for everyone to read, whoever runs this\numask 022\n')])
edit('themes/PKGBUILD', [('pkgrel=3', 'pkgrel=4')])

# The tests: tell the system's look from the login screen's own colours, which are the
# same as the default theme's, by the picture behind; and look at what the installer wrote.
edit('tests/machine.py', [
    ("AVATAR = (960, 553)  # on the login screen, a point of the circle around who logs in\n"
     "CORNER = (40, 40)    # and one where there is only the picture behind\n",
     "AVATAR = (960, 553)  # on the login screen, a point of the circle around who logs in\n"
     "CORNER = (40, 40)    # one where there is only the picture behind\n"
     "GLOW = (1560, 130)   # and one where that picture has its light, which a plain background does not\n"),
])
edit('tests/startup.py', [
    ("from machine import (AVATAR, BOOT_TIMEOUT, CORNER, Checks, Machine,",
     "from machine import (AVATAR, BOOT_TIMEOUT, CORNER, GLOW, Checks, Machine,"),
    ("            _, (avatar, corner) = machine.screen.pixels(AVATAR, CORNER)\n"
     "            checks.report(near(avatar, accent) and near(corner, background),\n"
     "                          'the login screen wears the theme, over the same picture', f'{avatar} {corner}')\n",
     "            _, (avatar, corner, glow) = machine.screen.pixels(AVATAR, CORNER, GLOW)\n"
     "            checks.report(near(avatar, accent) and near(corner, background) and not near(glow, corner),\n"
     "                          'the login screen wears the theme, over the same picture', f'{avatar} {corner} {glow}')\n"),
])
edit('tests/install.py', [
    ("    status, output = machine.run('systemctl --failed --no-legend')\n"
     "    checks.report(not output, 'no service failed', output)\n\n\ndef boot_with_password",
     "    status, output = machine.run('systemctl --failed --no-legend')\n"
     "    checks.report(not output, 'no service failed', output)\n"
     "    status, output = machine.run(\"stat -c '%a' /etc/fstab /etc/locale.conf /etc/default/grub /var/lib/kavat/theme | sort -u | tr '\\\\n' ' '\")\n"
     "    checks.report(output == '644 755', 'what the installer wrote can be read by everyone', output)\n\n\ndef boot_with_password"),
])
print('done')
