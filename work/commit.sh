#!/bin/bash
# Commit what was built on 16 November 2026 from the list of what was not, piece by piece. Nothing is pushed.
cd "$(dirname "$0")/.." || exit 1
commit() { git commit -q -m "$1

Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>" && git log --oneline | head -1; }
git reset -q
git add -A packages/kavat-remote packages/sunshine .gitignore && commit "Remote access: Tailscale, the SSH server and Sunshine behind one switch, off as the system comes"
git add -A packages/kavat-shell && commit "Kavat Shell: a setting that keeps what a notification says off the screen and out of the history"
git add -A packages/kavat-calamares installer && commit "The installer finds the disk of an earlier installation again by what it is; lazygit and lazydocker on the Software page"
git add -A packages/kavat-browser packages/kavat-base && commit "Kavat Browser: YouTube Shorts hidden, and a page installed as an app"
git add -A packages/kavat-wallpaper themes && commit "Wallpapers searched online, a video on one display, the lock showing the background, and the cat of kavat-fetch as a picture"
git add -A packages/kavat-shell-config && commit "The shell: port-kill and y for every user, zsh-completions and sudo on Esc twice, and the health line of kavat-fetch"
git add -A editor packages/kavat-kitty && commit "Neovim: Claude in a panel beside the editor, a Kitty window opened by remote control"
git add -A packages/kavat-hyprland packages/kavat-modes tests/modes.py && commit "A shortcut is given other keys; Incognito hides what notifications say and pauses remote access"
git add -A packages/kavat-settings tests/desktop.py && commit "Settings: the Remote access page, changing a shortcut, wallpapers online, Shorts and web apps, and the two new switches of the shell"
git add -A agent && commit "Ahead of phase 4, apart from the system: the test of the agent's model, and the skeleton of kavatd with its typed tools, its levels and its log"
git add -A && commit "Documents: what was built on 16 November from the list of what was not; D51"
git status --short | wc -l
