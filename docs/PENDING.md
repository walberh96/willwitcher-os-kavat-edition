# Willwitcher-OS Kavat Edition — Pending decisions

Updated on 7 December 2026 · [Design document](DESIGN.md) · [Interactive mockup](mockup/index.html)

## How it works

Only what waits for your decision is here. Everything else lives in the [design document](DESIGN.md) and in the mockup.

- **If you approve something**, it goes to the design document and to the mockup, and leaves this file.
- **If you reject it**, it is deleted from here and is not asked again.
- **To answer**, the number in the chat is enough ("D1 yes, D5 no"), or write the answer next to the decision in this file.

## Summary

Eight decisions wait, all from the plan to make Kavat one system: what the shell still carries of Noctalia, the seams between Kavat's own tools, and what is built on top once they are gone. The analysis behind them, with every file each one touches, is [`reports/making-kavat-one-system.md`](../reports/making-kavat-one-system.md); each decision is detailed at the end of this file. The next number is D68.

| # | Decision | Recommendation |
| --- | --- | --- |
| D58 | One owner per function: what Noctalia duplicates leaves the fork | Yes |
| D59 | The shell's look and settings come from Kavat's files | Yes |
| D60 | Registries of settings and of commands, grown from the two that exist | Yes, page by page |
| D61 | One grammar for `kavat`, and a shared Rust core | Yes |
| D62 | `kavatd` tells the system's events | Yes |
| D65 | The Kavat Handbook, built from the registries and shipped offline | Yes, after D60 |
| D66 | The Timeline: one undo for every kind of change | Yes |
| D67 | Layered configuration for every app | Yes |

Settled on 7 December 2026; they are in the design document, under "Desktop":

- **D63**, projects as workspaces: yes, as the mockup draws it, scene "Project". A rail down the left drawn by the shell, tabs pinned and on demand, services and windows, and `kavat-ci` for GitHub Actions. Kitty's own tabs on top were weighed as the cheaper way, and you kept the rail.
- **D64**, Kavat Guide: yes, as the mockup draws it over each tab. `Super+/` and `Super+F1`, the app's own keys, recipes, lessons checked by the state they leave, and Ask, which hands the question to Kavat.

Settled on 19 November 2026, all as recommended; they are in the design document, under "Local agent":

- **D52**, how OpenJarvis is Kavat's base: it is the brain, as it comes, at one commit; `kavatd` stays the only way to the system.
- **D53**, the voice: OpenJarvis' speech layer, with Supertonic added to it; VoiceStudio is left out.
- **D54**, what of OpenJarvis is left out or turned off: its shell and code tools, its cloud engines and its fallback, its analytics and its update check; its learning loop stays off.
- **D55**, Ollama and the model on the build PC: Ollama is installed there to run the model's test.
- **D56**, Kavat turning the machine off: it asks first, as it does for a package.
- **D57**, Arch's repositories as they were on 18 November 2026: yes, with Kavat Chromium 157. Every package was built again on it and the whole of the tests pass.

Settled on 16 November 2026:

- **D51**, the browser in Incognito mode: the blocker is always there, in Incognito more than anywhere. The browser of the mode is one apart, with the system's extensions as always and its settings in memory, closed and deleted on leaving the mode; Chromium's private windows, where no extension runs, are not what the mode opens. A blocker that is part of the browser itself, and not an extension, comes with the Chromium compiled here (D46).
- **D50**, remote access: yes, as proposed. Tailscale, the SSH server and Sunshine behind one switch, off as the system comes, on a page of its own; Tailscale's servers coordinate, with a field for a server of yours, and the terminal comes in with your keys. It is in the design document, under "Security and recovery".
- **D45**, the aliases and functions from Endgame, gone over: two for now, `port-kill <port>` and `y`, Yazi's wrapper. They are in the design document, under "Preinstalled software".
- **D46**, Kavat Browser's last part, which needs Chromium compiled: yes, it is compiled here. It was known from the start.
- **D47**, the network said in the installer: as the mockup draws it, on the bar of the live session; and the bar's network widget, there and on the installed system, opens the Network page when pressed. The installer's side bar does not say it, and nothing is asked of a mirror.
- **D48**, logging in by itself and the keyring: nothing asks for a password after that login. It is chosen in the installer, on the page where the password is set; that person's passwords are kept in a keyring with no password.
- **D49**, a VPN from its provider's file: yes, and Proton VPN's own app is an option too, in the installer, on the Network page and as the VPN of Incognito.

Settled on 15 November 2026:

- **D44**, the six AUR packages of the Development category (claude-code, supabase, stripe-cli, the Android SDK with its emulator, watchman and maestro): yes, reviewed one by one for kav's list, after the manual tests. Until then the installer's Software page offers only what is in Arch's repositories.
- **D45**, the aliases and functions from Endgame: they are in the `.zshrc` of <https://github.com/walberh96/willwitcher-OS-Endgame>, which may be read. They are left for later: many of them will be changed and some added first. Their place is ready, `~/.config/kavat/aliases.zsh`.
- **D41**, covers and pictures that come from the network: left as it is, not fetched.
- **D42**, `kavat-fetch` and `kavat-top` without forks: fastfetch stays without a fork for good; btop is forked in phase 4, with the agent.
- **D43**, the installer's steps: Calamares' own nine are kept, and the design and the mockup list them.

Settled on 14 November 2026:

- **D37**, the settings panel as a plugin of the shell or as C++ inside it: what counts is that the panel ends up as the mockup draws it, whatever it takes. It is built as a plugin as far as a plugin reaches that, and in C++ where it does not.
- **D38**, ripdrag now that Yazi drags by itself: dropped. Dragging is Yazi's own.
- **D39**, a name of its own for the shell: yes. It is Kavat Shell, with the command `kavat-shell`.
- **D40**, what the shell fetched from the network when it started: all of it removed or turned off. What was found and what was done is in the design document, under "Desktop".

## D58 · One owner per function

Most of Noctalia's own system no longer reaches you: the doors to its settings window open Kavat's panel, its lock screen is off, its night light and its light-or-dark switch left the control center. But it is all still in the fork, and some of it a command away: its ten palettes, the one called "Kavat Shell" among them, which is Noctalia's, renamed; its templates for other apps, five of which collide with Kavat's; its wallpaper picker and `/wall`; its wizard, which `/pan` still opens; its dock, desktop widgets and corners, which Kavat's panel now draws on a page of their own though the design has none; what asks `api.noctalia.dev`; its 29 translations. The report's section 1 has the whole map.

**What it means.** These leave the fork, each as its own patch so that any one can be kept: the theme engine and its palettes, the templates, the idle manager and the ScreenSaver service, the night light, the wizard, the dock, the desktop widgets and corners, what asks `api.noctalia.dev`, the translations, the leftovers (Noctalia's tagline and desktop entry, the `NOCTALIA_*` names, the debug panel). The two doors left to its settings window, a plugin's settings and the fallback when Kavat's panel is missing, open Kavat's panel or nothing. The wallpaper picker, the power-profile tile and widget, the shell's own network widget and the screen's text merge into Kavat's.

**Either way**, the bugs the report found are fixed, the first one before anything else: Kitty's remote-control password is committed to the settings history and sent by `kavat-history push`. Also safe mode, which wears Noctalia's palette and has no settings panel, and `Ctrl+Shift+X`, which Kitty takes from Neovim's marketplace.

**Recommendation: yes.** **If not**: they stay in the fork, hidden as they are now, and the doors left are closed.

## D59 · The shell's look and settings come from Kavat's files

Every setting of the shell changed from Kavat's panel is kept in the shell's state file, `~/.local/state/kavat-shell/settings.toml`, which wins over Kavat's template for good and is in no history: from the first change of a key, what the system says of it stops arriving, and Undo on those pages takes back some other change. The shell also writes GTK's light and dark on its own, beside `kavat-theme`; its interface scale and high contrast sit on the Accessibility page beside Kavat's own; and Kavat's text scale, transparency, blur and shadows do not reach it.

**What it means.** The panel writes the shell's settings to a file of `~/.config/kavat-shell/`, read over the template and kept by `kavat-history`; the shell's sync of GTK's colour scheme is off; every axis of `kavat-theme` reaches the shell, and the shell's copies leave the pages; `shell.lang` is English.

**Recommendation: yes.** **If not**: a change from the panel keeps shadowing the system's template, and the history does not keep it.

## D60 · Registries of settings and of commands, grown from the two that exist

The system already has two registries, each built for one reader: the agent's tools, `agent/kavatd/tools/*.toml`, with their names, levels, typed parameters and command lines; and the shell's settings, which `kavat-shell config settings-list` gives as data for the panel to draw. Kavat's own settings are placed by hand in the panel and written by `kavat-conf`, which knows each file itself, and the system's commands are a list `kavat` prints. The lists made by hand disagree: the panel has 34 pages, the palette's `/s` 32, the completion 22.

**What it means.** Kavat's settings take the shape of the shell's list, with the file and line each is written to and how it is applied, so the whole panel is drawn from data, keeping by hand only its special controls: the displays' arrangement, the wallpaper library, the lists of devices. The agent's tools grow the words a person types and an optional key, and become the system's commands: `kavat` and its completion, the palette's commands, the man pages, the Handbook and `help.commands` are made from them. The report's section 3 has the format.

**Recommendation: yes, page by page.** **If not**: the lists stay written by hand, and a test checks that they agree.

## D61 · One grammar for `kavat`, and a shared Rust core

Commands use three prefixes, `kav`, `kavat` and `kavat-*`, and several ways to set a value. Ten tools cannot be reached through `kavat`, `_kavat` lacks three of the words `kavat` takes, and `kav` has no completion. Tools in Python, Bash and Rust each carry their own paths and their own way to reach Hyprland.

**What it means.** `kavat <noun> <verb>` for everything, with the same verbs everywhere (`list`, `get`, `set`, `on`, `off`, `remove`) and completion for all of it, made from D60's registry; `kav` stays as the short name of `kavat packages`. A Rust crate, `kavat-core`, holds what the tools share, and a tool moves to it when it is touched, with no rewrite all at once.

**Recommendation: yes.** **If not**: `kavat` stays a dispatcher, and the missing words and completions are written by hand.

## D62 · `kavatd` tells the system's events

`kavatd` answers one question at a time over its socket and tells nothing by itself, so the widgets keep asking: the notes every minute, the modes, the remote mark and the network every five seconds. It is the place to hold the system's state and say when it changes: the mode, the theme, the project and the app in focus, a CI result, a recording, the VPN.

**What it means.** A subscription on `kavatd`'s socket; the widgets, the project's rail and the Guide listen instead of asking, and Kavat's alerts use the same stream.

**Recommendation: yes**: the rail and the Guide, approved, need to follow the focus without asking for it all the time. **If not**: they ask Hyprland and Kitty themselves, as the widgets do now.

## D65 · The Kavat Handbook

Nothing of the documentation reaches the installed system: no package installs it, no Kavat tool has a man page, and `kavat help` prints its own header. The Handbook is built with the packages, by mdBook, from a few hand-written pages and from the registries and the Guide's packs, so it cannot fall behind the system. It is installed in `/usr/share/doc/kavat/handbook/`, works offline and wears the theme. `kavat help <topic>` opens it at that page, `/h` in the palette searches it, every settings page has a `?` that opens its entry, and the man pages come from the same source. Its pictures are the ones the virtual-machine tests take, and it is what Kavat's memory reads as "the system's documents".

**Recommendation: yes, after D60**, since most of its pages are made from the registries. **If not**: the documents stay in the repository, and the Guide and Kavat's `help.*` tools are the help inside the system.

## D66 · The Timeline

There are eight ways back from a change, and none knows the others: `kav undo`, `kavat-rollback`, `kavat-history`, `kavat-displays undo`, Yazi's `V`, `kavat-backup restore`, the boot menu and the undo in Kavat's log. The system's snapshots are on no page of the panel. The Timeline is one page, and `kavat undo`, listing every change by time, what it did, and the right way back for each kind.

**Recommendation: yes.** **If not**: the eight ways back stay as they are.

## D67 · Layered configuration for every app

Some apps take the system's file and then yours on top, so an update of the system still reaches you: Kitty, zsh, Neovim, and in Hyprland your `keys.lua`, `skills.lua` and `monitors.lua`. Others are replaced whole by a file of yours: `~/.config/hypr/hyprland.lua` takes the place of the system's entire configuration, against the split files the design promised; `hypridle.conf` is rewritten whole by the panel; and Yazi's files reach only new users.

**What it means.** The system's file, then yours, for every app: Hyprland's configuration split into `binds`, `rules`, `monitors`, `look` and `autostart`, with yours adding to them; hypridle's times kept as settings; Yazi's files brought up to date by a migration.

**Recommendation: yes.** **If not**: a file of yours keeps replacing the system's, and the system's updates stop reaching it.
