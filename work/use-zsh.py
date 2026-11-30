"""Makes zsh the shell of the people the installer creates, puts it and the base tools in
the ISO, and checks them in the installation test. Run once the suite is not running."""


def edit(path, pairs):
    text = open(path).read()
    for old, new in pairs:
        assert text.count(old) == 1, (path, text.count(old), old[:60])
        text = text.replace(old, new)
    open(path, 'w').write(text)


edit('installer/modules/users.conf', [("    shell: /bin/bash\n", "    shell: /usr/bin/zsh\n")])
edit('installer/PKGBUILD', [('pkgrel=6', 'pkgrel=7')])
edit('iso/packages.x86_64', [
    ("# The installer. It takes itself out of the system it installs.\n",
     "# The terminal's shell: zsh with the system's prompt, and the everyday tools that come\n"
     "# with it. The live session keeps bash.\n"
     "kavat-shell-config\n\n"
     "# Compressed files, which the file manager opens as folders; NTFS disks; headsets\n"
     "7zip\nntfs-3g\nheadsetcontrol\n\n"
     "# The installer. It takes itself out of the system it installs.\n"),
])
edit('tests/install.py', [
    ("    status, output = machine.run(\"stat -c '%a' /etc/fstab",
     "    as_user = f'runuser -u {USER} -- env HOME=/home/{USER} TERM=xterm-kitty'\n"
     "    status, output = machine.run(f'getent passwd {USER} | cut -d: -f7; {as_user} zsh -i -c \"whence -w z ll; echo \\\\$STARSHIP_CONFIG\"; '\n"
     "                                 f'cd /home/{USER} && {as_user} STARSHIP_CONFIG=/usr/share/kavat/starship.toml starship prompt --status 1')\n"
     "    checks.report(output.startswith('/usr/bin/zsh\\nz: function\\nll: alias\\n/usr/share/kavat/starship.toml') and USER in output\n"
     "                  and '❯' in output, f\"{USER}'s shell is zsh, with the system's prompt and tools\", output)\n"
     "    # the fastest of five: the first one also builds what the later ones reuse\n"
     "    status, output = machine.run(f'for n in 1 2 3 4 5; do a=$(date +%s%N); {as_user} zsh -i -c exit; '\n"
     "                                 'echo $(( ($(date +%s%N) - a) / 1000000 )); done | sort -n | head -n 1', 60)\n"
     "    checks.report(output.isdigit() and int(output) < 100, 'a terminal opens its shell in under 100 ms', f'{output} ms')\n"
     "    status, output = machine.run(\"stat -c '%a' /etc/fstab"),
])
print('done')
