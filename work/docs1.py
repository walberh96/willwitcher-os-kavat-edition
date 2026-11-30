#!/usr/bin/env python3
"""Write into the design document what was built on 15 November 2026, second round."""
path = 'docs/DESIGN.md'
text = open(path).read()


def after(mark, new):
    global text
    assert mark in text, mark[:60]
    at = text.index(mark) + len(mark)
    text = text[:at] + new + text[at:]


def swap(old, new):
    global text
    assert old in text, old[:60]
    text = text.replace(old, new, 1)


after('''On entering Incognito, the normal browser windows already open are hidden in a separate workspace and come back on exit.
''', '''
**How it is built.** Since phase 3, in `packages/kavat-modes/`, and checked by `tests/modes.py`. It is built without `kavatd`, which is phase 4: the program that changes the mode is `kavat-mode`.

- **A mode is a file**, as above: the system's in `/usr/share/kavat/modes/`, the machine's in `/etc/kavat/modes/`, yours in `~/.config/kavat/modes/`. It can name the processor's profile, silence the notifications, stop units of the system and of the user, pause a video background, ask for the VPN and stop the terminal's history.
- **What a mode changes is written down and undone on leaving it**: only the units that were running are started again, and the processor's profile and the notifications go back to what they were. Every session starts in Coder, undoing what an earlier one left.
- **On the bar**, the three modes are a switch, drawn by a plugin of the shell, `kavat/modes`; `Super+Shift+M` goes to the next one, and the Modes page of the panel shows what each does.
- **Units of the system** are stopped by a small helper that runs as root without asking for a password, for the person at the machine only; it touches nothing but the units a mode of the system names, so a mode in a home folder cannot stop a service of the system.
- **Gamer** puts the processor on performance, silences the notifications, pauses a video background and stops the disk's index, the scheduled snapshots and the containers. A watch of the session enters it when Steam starts a game and goes back when the game ends; it can be turned off on the Modes page.
- **Incognito** needs a VPN that NetworkManager knows, WireGuard or OpenVPN, chosen on the Modes page or with `kavat-mode vpn <name>`. It brings it up, and is not entered if it does not come up. Then a table of nftables lets nothing out but through the VPN's device and to the VPN's server: if the VPN drops, nothing goes out. The terminal keeps no history while in it, and the clipboard is emptied on leaving.
- **Left for later**: what waits for the agent and the browser (the agent off or without history, private windows, the windows hidden), notifications without their content, the recent files, and the VPN's state on the bar.
''')

after('''- **In the file**: the layouts live in `~/.config/hypr/monitors.lua`, as a table of values. By default, a new display extends to the right.
''', '''
**How it is built.** Since phase 3, and checked by `tests/desktop.py`:

- **`kavat-displays`**, in `packages/kavat-hyprland/`, sets a display's mode, scale, rotation and place, and keeps one arrangement for each set of displays in `~/.config/hypr/monitors.lua`, which Hyprland's configuration reads. A set is known by what its displays are, not by their sockets.
- **A change is tried first**: it is worn at once, and undone by itself after ten seconds unless it is kept. The Displays page of the panel draws the displays to scale, changes the one that is pressed, and asks to keep or undo.
- **A disk that is plugged in** is mounted by udiskie, which shows a notice with two buttons: one opens it in Yazi, the other takes it out safely.
- **Left for later**: placing by dragging, the main display, the workspaces of each display, the arrangement changing by itself when a display is plugged in during a session, the per-game profile, the GPU page, the lights and the microphone's noise suppression.
''')

after('''mpvpaper is in the AUR and not in the official repos, so it comes in through `[kavat]` already built. If it caused problems, any other wallpaper player would do: the panel talks to a layer of its own, not to mpvpaper directly.
''', '''
**How it is built.** Since phase 3, in `packages/kavat-wallpaper/` and `packages/mpvpaper/`, and checked by `tests/desktop.py`:

- **`kavat-wallpaper set <file>`** takes an image or a video. An image is drawn by the shell. A video is played by mpvpaper, on every display, over a still frame of it that the shell draws; the session puts it back when it starts.
- **The library** is the two folders, made for every new user. The Wallpaper page of the panel shows them as pictures, filtered by kind, with the theme's own picture first; pressing one sets it. In Yazi, `W` sets the file under the cursor.
- **The video stops** while a window covers the whole screen, which is mpvpaper's own doing, and in Gamer mode, which `kavat-mode` asks for. Sound, fit and GPU decoding are settings of the page.
- **The theme from the background**: `kavat-wallpaper palette` reads the picture, or the video's still frame, and writes a palette: the neutrals take the hue most of the picture has, and the accents are the hues that stand out in it. `kavat-theme` then adjusts it for contrast as it does any palette. While the theme wears that palette, a new background makes it again.
- **Left for later**: a background for each display, the slideshow, the moving preview of a video in the library, and the login and the lock showing the still frame.
''')

swap('''- **Left for later in this phase**: the mode by the sun instead of the clock, profiles and rules,''',
     '''- **Profiles**: `kavat-theme profile save work` keeps the settings in force under a name, `kavat-theme profile work` wears them, and `kavat-theme profile` lists them. The Appearance page has them as buttons.
- **A palette someone made**: `kavat-theme add <file or address>` checks that it is a palette and keeps it among yours.
- **Left for later in this phase**: the mode by the sun instead of the clock, rules that change the profile,''')
swap('''the theme from the wallpaper, the per-app override, `kavat-theme add`, having boot follow''', '''the per-app override, having boot follow''')

after('''* **Per-application firewall**: the first time an app wants to reach the network, the system asks; the rules are seen and changed in the panel. The games that Steam launches use Steam's rule, so it does not ask for each game.
''', '''
**How it is built.** Since phase 3, and checked by `tests/backup.py` and `tests/desktop.py`:

- **The firewall** is in `packages/kavat-base/`: one table of nftables that closes everything incoming but the answers to what the machine asked for, put up before the network by `kavat-firewall.service`. A door of your own is a line in a file of `/etc/kavat/firewall.d/`.
- **Snapshots of `/home`**, in `packages/kavat-backup/`: snapper takes one every hour and keeps the last day's, a week of daily ones and a month of weekly ones. In Yazi, `V` lists the previous versions of what is under the cursor, with what changed; Enter goes to that version in a new tab, to copy from it, and `Ctrl+R` puts it back beside the one of now.
- **The history of the settings**, `kavat-history`: a git repository of its own that keeps the files of your settings where they are. Every change made in the panel is kept with what it was, and a change made by hand within ten minutes. `kavat-history undo` goes back one change at a time, `back <mark>` to any of them, and the system follows. The panel's Undo, History and Export buttons are these.
- **Sync**: `kavat-history remote <address>` and `push` send the history to a private repository, and `kavat-history clone <address>` brings it to another machine and wears it. Keys and passwords are left out of it.
- **Backups off the computer**, `kavat-backup`: restic copies the home folder, encrypted, to a folder of an external disk or to another machine over SSH. The key is made the first time; without it the copies cannot be opened. It can be made daily or weekly by itself, and a failure is said in a notice. The Backup & sync page of the panel has all of it.
- **Left for later**: optional encrypted DNS, the sandbox profiles and Flatpak, the check after updating, the keyring, the indicators of microphone, camera and screen, and the per-application firewall.
''')

swap('''- **`Super+T`** opens it. Seventeen pages of the twenty-six are built:''', '''- **`Super+T`** opens it. Nineteen pages of the twenty-six are built:''')
swap('''and **Language & region**, with which keyboard comes first. The other nine are listed and say what they wait for.''',
     '''**Language & region**, with which keyboard comes first; **Modes**, with what each mode does and what Gamer and Incognito need; and **Backup & sync**, with the snapshots, the backups and the history. Wallpaper and Displays are whole pages now: the library with its pictures, and each display's mode, scale, rotation and place. The other seven are listed and say what they wait for.''')
swap('''- **Left for later**: the other nine pages, changing a screen's resolution or place, searching inside the pages, the undo and its history, changing a shortcut, export and import, and the guaranteed dependencies.''',
     '''- **Undo, History and Export**, at the foot of every page, are the history of the settings: Undo takes the last change back, History opens all of them in the system's picker, and Export leaves the settings as one file.
- **Left for later**: the other seven pages, searching inside the pages, changing a shortcut, and the guaranteed dependencies.''')
swap('''- **Left for later**: the indicator in the status bar while a copy works out of sight, and the line that says how many items are ready to paste; the wallpaper action, the opening rules''',
     '''- **`W` sets the file under the cursor as the background, and `V` shows its previous versions**, from the snapshots of the home folders.
- **Left for later**: the indicator in the status bar while a copy works out of sight, and the line that says how many items are ready to paste; the opening rules''')
open(path, 'w').write(text)
print('written')
