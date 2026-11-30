#!/usr/bin/env python3
"""CLAUDE.md and the README: what was built on 15 November 2026, second round."""


def edit(path, pairs):
    text = open(path).read()
    for old, new in pairs:
        assert old in text, (path, old[:60])
        text = text.replace(old, new, 1)
    open(path, 'w').write(text)


edit('CLAUDE.md', [
    ('''What the tests share is in `tests/machine.py`. The last ten work on a layer over the installed disk, so they do not change it.''',
     '''- `tests/modes.py [--encrypted]`: on the same disk, presses the modes on the bar and checks what Gamer stops and gives back, that a process that looks like a game of Steam's brings Gamer, and that Incognito needs a VPN, brings it up, lets nothing out but through it and keeps the terminal from writing its history.
- `tests/desktop.py [--encrypted]`: on the same disk, sets an image and a video as the background, takes a palette from the image, changes the display's mode and checks that it is undone unless kept, and checks the watch for disks and the firewall.
- `tests/backup.py [--encrypted]`: on the same disk, takes snapshots of the home folders and finds a changed file in them, undoes changes of the settings through their history, and makes an encrypted backup to a folder and brings a file back from it.

What the tests share is in `tests/machine.py`. The last thirteen work on a layer over the installed disk, so they do not change it.'''),
    ('''`kavat-find`, the file search, is in `packages/kavat-find/`''',
     '''`kavat-mode` is in `packages/kavat-modes/`: the modes are the files in `modes/`, `kavat-mode-root` is the part that runs as root through pkexec, and `shell/` is the plugin that draws the switch on the bar. `kavat-wallpaper` is in `packages/kavat-wallpaper/`, and mpvpaper, which Arch's repositories do not have, is built in `packages/mpvpaper/`. `kavat-displays` is in `packages/kavat-hyprland/`. `packages/kavat-backup/` has `kavat-history`, `kavat-backup`, the previous versions picker and snapper's configuration for `/home`. The firewall is in `packages/kavat-base/`.

`kavat-find`, the file search, is in `packages/kavat-find/`'''),
    ('''the theme system, `kavat-theme`, the system's own boot menu''', '''the theme system, `kavat-theme`, with profiles, the system's own boot menu'''),
    ('''and `kavat-settings` is the first pages of the settings panel, as a plugin of the shell; the rest of the design is not implemented.''',
     '''`kavat-settings` is most of the pages of the settings panel, as a plugin of the shell, `kavat-mode` switches the system between Coder, Gamer and Incognito, `kavat-wallpaper` sets an image or a video as the background, `kavat-displays` arranges the displays, and `kavat-backup` and `kavat-history` keep the home folder and the settings; what waits for the agent and the browser is not implemented.'''),
])
edit('README.md', [
    ('''The settings panel has seventeen of its pages, on `Super+T`:''',
     '''The system has three modes, switched on the bar: Coder, Gamer, which frees the machine for a game, and Incognito, which sends everything through a VPN and lets nothing out when it drops. The background can be an image or a video, and the theme can take its colours from it. The displays are arranged from the panel, each set of them with its own arrangement. The home folders have a snapshot every hour, every change of the settings is kept and can be undone, and `kavat-backup` makes encrypted copies off the computer. Everything incoming is closed by a firewall. The settings panel has nineteen of its pages, on `Super+T`:'''),
])
print('written')
