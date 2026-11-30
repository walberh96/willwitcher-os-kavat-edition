#!/usr/bin/env python3
"""The design, the manual tests, the README and CLAUDE.md: the browser, the projects, the
one command, the palette, the screen's text, the lights, the marketplace and the Privacy
page, built on 15 November 2026."""


def edit(path, pairs):
    text = open(path).read()
    for old, new in pairs:
        assert old in text, (path, old[:70])
        text = text.replace(old, new, 1)
    open(path, 'w').write(text)


edit('docs/DESIGN.md', [
    # the browser
    ('''- **Blocker**: start with uBlock Origin bundled and move to a native blocker only if needed, because Chromium limits more and more what blocking extensions can do.
''', '''- **Blocker**: start with uBlock Origin bundled and move to a native blocker only if needed, because Chromium limits more and more what blocking extensions can do.

**How it is built.** Since phase 3, in `packages/kavat-browser/` and `packages/kavat-widevine/`, and checked by `tests/browser.py`. It is layer 1, whole: Chromium as Arch builds it, with nothing compiled here. Layer 2, the patches, is not started; what would need it is listed at the end.

- **`kavat-browser`** is the command, and `Super+B` its key. It runs Chromium with its own settings folder, `~/.config/kavat-browser/`, under its own window name, with the system's policies and its two extensions loaded from the system's files. Links open in it.
- **The policies**, in `/etc/chromium/policies/managed/`, turn off what a browser does behind your back: the usage reports, the sign-in, the advertising topics and measurements, running after it is closed, and asking to be the default.
- **The blocker** is uBlock Origin Lite, the one that works with the extensions Chromium still allows. Its lists come inside it, so it blocks from the first start with no network. uBlock Origin itself can no longer be loaded in Chromium.
- **The Kavat extension** is the system's own: the command console on `Ctrl+Shift+K`, a window where a command is found by typing and run with Enter; the start page, with the clock, the search and the sites most gone to, in the theme's colours; `Ctrl+Shift+S` and the right button's "Save to the notes"; and zen mode on `Ctrl+Shift+Z`.
- **Its line to the system** is a small program, `browser-host`, that only the Kavat extension may start. Through it the extension gets the theme's colours, the mode in force and your own commands, from `~/.config/kavat/browser/commands.toml`, and sends a clipping, which becomes a note with the page's address, what was selected as a quote, and the tag `clip`. The other way, `kavat-browser command "<name>"` asks the open browser for a command of its console.
- **The modes**: in Incognito every window it opens is a private one, the ones that were open are put out of sight until the mode is left, and nothing is saved to the notes; in Gamer the tabs out of view go to sleep.
- **Files**: uploads and "save as" open Yazi, through the portal, and "show in folder" opens Yazi at the download.
- **Protected video**: `kavat-widevine` fetches the module from Google when it is built and puts it where Chromium looks for it.
- **The theme**: light and dark follow the system at once. The colours of the browser's own bars are Chromium's, not the palette's: that needs layer 2.
- **Left for later**: the patches of layer 2 (the palette on the browser's own bars and internal pages, hiding native panels, a browser profile for each mode); the albums and the panel of notes about a site, and the screenshot in a clipping; and the agent's side panel, which is phase 4.
'''),
    # the editor's marketplace
    ('''- **Left for later**: the marketplace, the Editor page of the panel, the side panels and the shortcut presets other than VS Code's.''',
     '''- **The marketplace** is store.nvim, in the package like the rest, on `Ctrl+Shift+X`. It asks the network for its list of plugins when it is opened, and what it installs is a file of yours in `lua/plugins/`, which lazy.nvim fetches. The count of what is looked at and installed that it sends to its author is turned off.
- **Left for later**: the marketplace's categories and the system's own additions to it, the side panels and the shortcut presets other than VS Code's.'''),
    # the desktop: projects, kavat, palette, screen text
    ('''**Calculator in the palette.** Typing a calculation or a unit conversion in `Super+D` gives the result, computed on the machine, and Enter copies it.
''', '''**Calculator in the palette.** Typing a calculation or a unit conversion in `Super+D` gives the result, computed on the machine, and Enter copies it.

**How it is built.** Since phase 3, and checked by `tests/desktop.py`:

- **The palette** is the shell's launcher with the system's own things added by a plugin, `kavat/palette`, each behind its word: `/s` the pages of the settings, `/f` files by name, `/pr` the projects, `/m` the modes, `/k` packages, which Enter hands to `kav` in a terminal, and `/n` the notes, where words that find nothing are saved as a note. Apps, the calculator, the clipboard and the rest are the launcher's own.
- **Projects**: `kavat-project new <name>` makes one for a folder, and `kavat-project open <name>` goes to its workspace and opens what it is made of: a terminal and the editor in its folder, and whatever else its file says, files, the browser with a profile of the project's own, or any command. Opening one that is open only goes to it. The Projects page of the panel lists them.
- **`kavat`** is the one command: `kavat theme`, `mode`, `wallpaper`, `displays`, `project`, `notes`, `find`, `browser`, `packages`, `doctor`, `backup`, `history`, `settings`, `set`, `fetch` and `top` are the system's programs under one name, with Tab offering what each takes.
- **The screen's text**: `Shift+Print` reads a region of the screen with tesseract, in English and Spanish, on the machine, and copies what it says.
- **On the bar**, beside the modes: a mark when an app uses the microphone, the camera or the screen, and which of the two keyboards is in use. Both are the shell's own widgets.
- **Left for later**: windows and browser tabs in the palette, one grammar shared with the browser's console and Neovim's, passing what is not found to the agent, a project remembering its windows' places, and the cheat sheet of the app in focus.
'''),
    # lights
    ('''- **Left for later**: placing by dragging, the main display, the workspaces of each display, the arrangement changing by itself when a display is plugged in during a session, the per-game profile, the card's sensors on the bar and the lights.''',
     '''- **The lights** take the theme's accent when OpenRGB is installed: the theme leaves the colour in a file and a helper hands it to OpenRGB, at each change of theme and when the session starts. OpenRGB is among the Games of the installer's Software page.
- **Left for later**: placing by dragging, the main display, the workspaces of each display, the arrangement changing by itself when a display is plugged in during a session, the per-game profile, the card's sensors on the bar, and the lights changing with the mode and with Kavat's voice.'''),
    # privacy
    ('''- **Left for later**: optional encrypted DNS, the sandbox profiles and Flatpak, the automatic test of the graphical boot after updating, the indicators of microphone, camera and screen, and the per-application firewall.''',
     '''- **Who listens and who reaches out**: the bar marks an app that uses the microphone, the camera or the screen. The per-application firewall is OpenSnitch, which asks the first time a program wants to reach the network; it is not on as the system comes, because it asks often at first: the Privacy & network page of the panel turns it on, and shows the firewall's state and the doors you opened. Flatpak and OpenSnitch are among the installer's programs.
- **Left for later**: optional encrypted DNS, the sandbox profiles, the automatic test of the graphical boot after updating, and the record of who used the microphone, the camera and the screen.'''),
    # the panel
    ('''- **`Super+T`** opens it. Twenty pages of the twenty-six are built:''', '''- **`Super+T`** opens it. Twenty-three pages of the twenty-six are built:'''),
    ('''**GPU** shows the card's sensors. The other six are listed and say what they wait for: the terminal's shell, the browser, the projects, the agent, its skills, and privacy.''',
     '''**GPU** shows the card's sensors; **Browser**, which browser opens links, the console's commands, the blocker and Widevine; **Projects**, the projects, to open and to make; and **Privacy & network**, the firewall and who reaches the network. The other three are listed and say what they wait for: the terminal's shell, the agent and its skills.'''),
    ('''- **Left for later**: the other six pages, searching inside the pages,''', '''- **Left for later**: the other three pages, searching inside the pages,'''),
])

edit('docs/MANUAL-TESTS.md', [
    ('''## 12. What has not changed, once more
''', '''## 12. The browser

- [ ] **`Super+B`** opens Kavat Browser on its start page: the clock, the search, and the sites you go to most once there are some, in the theme's colours. Change the mode of the theme to light: a new tab is light.
- [ ] **Ads**: open a news site you know to be full of them: they are gone. The blocker's button on the toolbar turns it off for that site.
- [ ] **The console**: `Ctrl+Shift+K`, type `zen`, Enter: the page takes the whole screen; again to come back. Try "close other tabs", "sleep other tabs", "copy link", "downloads" (Yazi opens on the downloads).
- [ ] **Your own command**: add one to `~/.config/kavat/browser/commands.toml` (the file has examples), open the console: it is there.
- [ ] **A clipping**: select a paragraph on a page, `Ctrl+Shift+S`. The button on the toolbar shows a tick; the note is in `Super+Shift+N`, tagged `clip`, with the address and the paragraph as a quote. The right button's "Save to the notes" does the same.
- [ ] **Files**: on a page that uploads a file, the window that opens is Yazi; the same for "Save as". After a download, "Show in folder" opens Yazi at the file. *The window to pick a file was never seen from the browser: the test opens the browser but uploads nothing.*
- [ ] **Protected video**: play something on Netflix, Prime Video or Spotify's web player. *Never tried: it needs your account. If it says the browser is not supported, note the exact words: Google retires old versions of the module.*
- [ ] **The modes**: with the browser open, enter Incognito: its window goes out of sight, and `Super+B` opens a private window. Leave the mode: the first window is back. Enter Gamer with several tabs open: the tabs out of view have gone to sleep (they reload when you go to them).
- [ ] **Look for what is missing from the browser you use now.** It is Chromium with the system's policies: sync with a Google account is off, and extensions install from the Chrome Web Store as usual. Say what you miss.

## 13. Projects, the palette and the rest

- [ ] **A project**: in a terminal, inside a folder of yours, `kavat project new <name>`; then `kavat project open <name>`: an empty workspace gets a terminal and the editor in that folder. Go to another workspace and open it again: it only takes you there. On the Projects page of the settings it is listed.
- [ ] **The palette**: `Super+D`, then `/s dis` (Displays), `/f` and part of a file's name, `/pr`, `/m gamer`, `/k htop`, `/n` and a few words. Enter on each does what it says. *The typing in the launcher was not tried by the tests: note any of the six that shows nothing.*
- [ ] **`kavat`** and Tab, in a terminal: it offers its words; `kavat mode` and Tab offers the modes.
- [ ] **The screen's text**: `Shift+Print`, drag over some text on the screen, paste it somewhere: it is the text. Try it on Spanish text too.
- [ ] **On the bar**: start a call or a recording: a mark shows that the microphone is in use. `Alt+Shift` changes the keyboard, and the bar says which.
- [ ] **Neovim's marketplace**: `Ctrl+Shift+X` in the editor, with the network: a list of plugins to look through; install one and restart the editor: it is there. *Never tried with a network.*
- [ ] **The lights**, if your keyboard or tower has them: `kav install openrgb`, then change the theme's accent: they take it. *Never tried: it depends on OpenRGB knowing your devices.*
- [ ] **Privacy & network page**: it says the firewall is closed. "Turn it on" installs OpenSnitch; open a few apps and answer its questions. Say whether you want it on from the start.

## 14. What has not changed, once more
'''),
    ('''- The settings panel has twenty pages of twenty-six; the rest say what they wait for.''',
     '''- The settings panel has twenty-three pages of twenty-six; the rest wait for the agent, or are the terminal's shell.'''),
    ('''- Neovim's marketplace, the per-application firewall, the lights, and a profile for each game.''',
     '''- In the browser: the palette's colours on its own bars, a profile for each mode, albums, and the agent's panel.
- A profile for each game, encrypted DNS, the sandbox profiles, and placing the displays by dragging.'''),
])

edit('README.md', [
    ('''The settings panel has twenty of its pages, on `Super+T`:''',
     '''The browser is Kavat Browser, on `Super+B`: Chromium with the system's policies, a blocker that works from the first start, a command console, clippings that go to the notes, and Widevine. A project is a workspace under a name, opened as it was left; `kavat` is one command for all of the system's own; and the launcher finds settings, files, projects, modes, packages and notes. The settings panel has twenty-three of its pages, on `Super+T`:'''),
])
edit('CLAUDE.md', [
    ('''What the tests share is in `tests/machine.py`. The last thirteen work on a layer over the installed disk, so they do not change it.''',
     '''- `tests/browser.py [--encrypted]`: on the same disk, opens the browser with `Super+B`, checks that its two extensions are loaded from the system's files, speaks to its host as the extension does, saves a clipping to the notes, asks the open browser for a command from outside, and hides it with a mode.

What the tests share is in `tests/machine.py`. The last fourteen work on a layer over the installed disk, so they do not change it.'''),
    ('''`kavat-find`, the file search, is in `packages/kavat-find/`''',
     '''Kavat Browser is in `packages/kavat-browser/`: `kavat-browser` is the launcher over Arch's Chromium, `extension/` the Kavat extension, whose identity comes from the key in its manifest, `browser-host` the program it talks to, and `policies.json` Chromium's policies; the blocker is fetched as released when the package is built, and `packages/kavat-widevine/` fetches Widevine from Google. Nothing of Chromium is compiled. `kavat`, the one command, and `kavat-project` are in `packages/kavat-shell-config/`; the launcher's providers are a second plugin of the shell, `packages/kavat-settings/palette/`.

`kavat-find`, the file search, is in `packages/kavat-find/`'''),
])
print('written')
