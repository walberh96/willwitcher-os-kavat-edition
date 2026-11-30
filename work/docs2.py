#!/usr/bin/env python3
"""Add to the manual tests what was built on 15 November 2026, second round."""
path = 'docs/MANUAL-TESTS.md'
text = open(path).read()


def swap(old, new):
    global text
    assert old in text, old[:60]
    text = text.replace(old, new, 1)


swap('''## 9. What has not changed, once more
''', '''## 9. Modes

- [ ] **The bar** has Coder, Gamer and Incognito, with Coder lit. Compare with the mockup's bar.
- [ ] **Gamer**: press it. A notice says so; notifications are silent (send one: `notify-send test`); `powerprofilesctl get` says performance. Press Coder: all of it is back. **`Super+Shift+M`** goes to the next mode.
- [ ] **Gamer by itself**: start a game from Steam, once Steam is installed: the bar goes to Gamer, and back when the game closes. *Never tried with a real game: the test uses a process that looks like one.*
- [ ] **Incognito without a VPN**: press it: a notice says it needs one, and the bar stays on Coder.
- [ ] **Incognito with your VPN**: import your Proton VPN or other file (`nmcli connection import type wireguard file <file>`, or `type openvpn`), choose it on the Modes page of the settings, and press Incognito. Check your address on a web page: it is the VPN's. Then bring the VPN down by hand (`nmcli connection down <name>`): **nothing should load** until you go back to Coder. *This is the most important check of this part: the test machine has no network, so the guard was only tried against a VPN that leads nowhere. Note exactly what happens.*
- [ ] **In Incognito**, type a command in a new terminal, leave the mode, and look for it with the up arrow in another new terminal: it is not there. What you copied in the mode cannot be pasted after leaving.
- [ ] **Modes page** (`Super+T`, Modes): the three cards say what each does; "New mode" opens a file of your own.

## 10. The background and the displays

- [ ] **Wallpaper page**: put a few images in `~/Pictures/Wallpapers/images` and a video in `~/Pictures/Wallpapers/live`. They show as pictures; pressing one sets it. In Yazi, `W` on a file sets it too.
- [ ] **A video** plays as the background, on both monitors. Open a window full screen (`Super+F`): the video should stop, to save the graphics card. In Gamer mode it stops too. Try Sound and Fit. *Watch `kavat-top` while it plays and say how much of the processor and the graphics card it takes: the virtual machine has no graphics card to measure.*
- [ ] **After a restart** the video plays again.
- [ ] **Colours from it**: turn it on with a colourful image: the whole system takes its colours. Change the image: the colours change. Say whether the result is good to look at with three or four different pictures; this is the part most likely to need tuning by eye.
- [ ] **Displays page**: your two monitors are drawn. Press one, change its resolution: it changes, and a line asks to keep it. Do not press Keep: after ten seconds it goes back. Change it again and press Keep.
- [ ] **Place**: put one monitor to the left of the other, and above. Keep the one you like. Restart: it is as you left it. *Two monitors were never tried: the virtual machine has one.*
- [ ] **Rotation and scale** on one monitor.
- [ ] **A USB stick**: plug it in: a notice offers to open it in Yazi and to take it out. Try both buttons. Try an NTFS stick if you have one.
- [ ] **Profiles**: on Appearance, type a name and press "Save current"; change the look; press the profile: the look comes back.

## 11. Backups and history

- [ ] **Previous versions**: an hour after installing, or after `sudo snapper -c home create`, change a file in your home folder; in Yazi press `V` on it: the list shows the version from before, with what changed. `Ctrl+R` puts it back beside the file. Delete a file, press `V` on its folder, Enter: a new tab opens inside the snapshot, and the file can be copied back from there.
- [ ] **Undo**: change a few things in the settings panel, then press **Undo** at the foot of the page, twice: each press takes one change back, and the system follows. **History** lists them all; Enter on one goes back to it.
- [ ] **Export** leaves a file in your home folder; say whether you want Import in the panel too.
- [ ] **A backup**: on Backup & sync, type a folder of an external disk as the place and press Enter; press "Back up now". Then `kavat-backup list`, and `kavat-backup restore latest ~/Documents/<a file> /tmp/back`. **Write the key down** (`kavat-backup key`). *A backup to another machine over SSH (`sftp:you@host:/folder`) was never tried.*
- [ ] **Sync**: with a private repository of yours, type its address in "Sent to", press Enter, then "Send now". *Never tried against a real server; it needs your SSH key to be set up for git.*
- [ ] **The firewall**: `sudo nft list table inet kavat_firewall` shows it. From another machine of your network, `ping` this one works and nothing else answers. *If something you use needs an open door (a local server, KDE Connect, a game), say which: a door is one line in `/etc/kavat/firewall.d/`.*

## 12. What has not changed, once more
''')
swap('''- The settings panel has seventeen pages of twenty-six; the rest say what they wait for.''',
     '''- The settings panel has nineteen pages of twenty-six; the rest say what they wait for.''')
swap('''- Profiles, and the theme following the sun instead of the clock.
''', '''- The theme following the sun instead of the clock, and rules that change the profile.
- In the modes: all that waits for the agent and the browser, and the VPN's state on the bar.
- Displays: placing by dragging, the main display, and a background for each display.
- The installer's Software step, Neovim's marketplace, the per-application firewall, the keyring and the GPU page.
''')
swap('brought up to date on 15 November, for phase 3', 'brought up to date on 15 November, twice, for phase 3')
open(path, 'w').write(text)
print('written')
