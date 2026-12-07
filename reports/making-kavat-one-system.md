# Kavat is still two systems: the plan to make it one

Kavat Shell still carries Noctalia's own system inside it. Since the end of November most of it no longer reaches you: the doors to its settings window open Kavat's panel, its lock screen is off, its night light and its light-or-dark switch left the control center. But it is all still in the fork, a command or a missing panel away, and part of it writes where Kavat writes: every setting of the shell changed from Kavat's panel is kept in a file of the shell's that wins over Kavat's for good and is in no history. Kavat's own tools, built one by one and each well, speak several dialects: three prefixes, several ways to set a value, three lists of the settings pages that disagree, eight ways back from a change. This report proposes one owner for every function, registries that every surface is made from, building on the two halves that already exist, and the two pieces asked for on 7 December 2026: projects that open as a workspace with tabs down the left side, and a guide that teaches the app in front of you.

It asks for ten decisions, **D58 to D67**. Two were taken on 7 December 2026: the project's workspace with its rail (**D63**) and Kavat Guide (**D64**) are approved, are in [`docs/DESIGN.md`](../docs/DESIGN.md), under "Desktop", and the mockup draws them, scene "Project": [`docs/mockup/index.html#scene=project`](../docs/mockup/index.html#scene=project). The other eight wait in [`docs/PENDING.md`](../docs/PENDING.md).

**How it was checked.** First against the repository at `52c0f58`, on the Mac, and then again against `05f2124`, the state the work was left in on 29 November 2026, 111 commits later; what follows is the second reading. Noctalia 5.4.1's release tarball, the one `packages/kavat-shell/PKGBUILD` names, whose sha256 matched (`6069d922…597fa`), was read with Kavat's patches applied, so the texts quoted are the ones Kavat ships. Nothing was built or run. What depends on runtime behaviour is marked **to verify**, and section 9 lists it. Noctalia paths are relative to `noctalia-5.4.1/` inside that tarball; the others are relative to this repository.

## 1. Noctalia still ships a second system

### What is already done

The work of 16 to 29 November closed a good part of what the first reading found, and this plan builds on it:

- **One lock screen.** The shell's own is off (`[lockscreen] enabled = false` in `themes/templates/shell/kavat-theme.toml`), and the power menu's Lock runs `loginctl lock-session`, which brings up hyprlock.
- **The doors to the settings.** `system-settings.patch` sends the launcher's button, the control center's, the `settings` widget, a middle click on a widget, the desktop entry's action and `msg settings-open` to Kavat's panel, and `kavat-shell config settings-list` gives every setting of the shell as data, which the panel draws as pages of its own: Launcher, Notifications, OSD, Panels, Dock & desktop, Screenshots, Kavat Shell, and groups added to Accessibility, Displays, Sound, Network and Privacy.
- **What the system decides is kept out of those pages** (`SHELL_OWNED`, `packages/kavat-settings/settings/panel.luau:2163`): the theme, the wallpaper, the lock and idle, the font, the corners and the animations, the language, the plugins, the night light, the wizard, the power actions.
- **The control center** has no night light and no light-or-dark switch, and the Bar page no longer offers the shell's `nightlight`, `theme_mode` and `wallpaper` widgets.
- **The keyboard's own keys** (volume, brightness, media) are bound to the shell, with its OSD; `Print` is the shell's screenshot; Noctalia's logo is replaced by Kavat's (`packages/kavat-shell/kavat-shell.svg`).

### What is still there

**The settings window can still open.** Two doors are left (`system-settings.patch` itself says the second):

- `kavat-shell msg settings-open-plugin <id>` and a plugin's `noctalia.openSettings()` go to `openPluginSettings` (`src/shell/panel/panel_manager.cpp:3183-3200`), which is not patched: any plugin of someone else's that has settings opens Noctalia's window.
- When Kavat's panel is not there, every door falls back to Noctalia's window. That is the case in safe mode, below.

**The theme still has two sources of truth.**

- **The palette called "Kavat Shell" is Noctalia's.** It is the default `builtinPalette` (`src/config/config_types.h:1849`) and the fallback (`src/theme/theme_service.cpp:79`), one of ten built-in palettes, made out of "Noctalia" by `rename.py`. Kavat's palette is "Kavat", under Source → Custom. Kavat's panel no longer shows the shell's Theme group, but the wizard (`setup_wizard_panel.cpp:35,80`) and the wallpaper panel (`wallpaper_panel.cpp:645`) still offer the shell's palettes.
- **Its own palette from the wallpaper**: ten schemes (`src/theme/scheme.h`), also `kavat-shell theme <image>`, beside Kavat's own extractor, `kavat-wallpaper palette`.
- **Twenty templates for other apps** (`assets/templates/builtin.toml`) and a community store. Kavat turns them off and its panel does not draw them, but `config-set` still reaches them, and five collide with Kavat's: Kitty (an include that wins over Kavat's), GTK (an `@import` appended through Kavat's link), Hyprland (broken by the renaming: it writes `noctalia.lua` and requires `"kavat-shell"`, `hyprland/apply.sh:17,47,57` in the renamed tree), btop and Qt.
- **Two writers of GTK's light and dark.** `sync_color_scheme` is on (`src/config/config_types.h:1856`) and nothing turns it off: the shell writes `org.gnome.desktop.interface color-scheme` after each change (`src/app/application_services.cpp:108-123`), as `themes/templates/gtk/template.toml:8` does.
- **Axes on both sides, now on the same pages.** The shell's interface scale and high contrast sit on Kavat's Accessibility page beside Kavat's text scale and contrast, and its borders, shadows and transparency on Panels › Look beside the theme's effects. Kavat's text scale, transparency, blur and shadows do not reach the shell (`themes/templates/shell/kavat-theme.toml` carries the palette, the mode, the corners, the font and the animations).

**Every setting of the shell changed from Kavat's panel wins over Kavat's for good.** The panel writes the shell's settings through `kavat-shell msg config-set` (`panel.luau:2230`), which keeps them in `~/.local/state/kavat-shell/settings.toml` (`src/config/cli.cpp:279`, `config_service.cpp:572`). That file wins over `~/.config/kavat-shell/kavat-theme.toml`, so from the first change of a key, what the system's template says of it stops arriving: the bar, the screenshots, the control center, whatever was touched. And `kavat-history` does not keep that file (`packages/kavat-backup/kavat-history:24`): Undo on those pages takes back some other change.

**Safe mode wears Noctalia.** `packages/kavat-boot/kavat-session:18-19` seeds only `setup_wizard_enabled = false`: no Kavat palette, no plugins, so no settings panel, and every door to the settings opens Noctalia's window.

**The language.** `shell.lang` is set nowhere and the panel keeps it out, so the shell follows `LANG` (`src/i18n/i18n_service.cpp:33`), which the installer's Location step writes (`installer/settings.conf:43-45`). The package ships 29 translations, Spanish among them: an installation with a Spanish locale shows the shell in Spanish, against the rule of 13 November 2026.

### The whole map

Each function of the shell, what is left of it today, and what this plan does with it. **Remove**: Noctalia-only; it leaves the fork with its settings, widgets, IPC verbs and texts. **Merge**: two ways to the same thing; the one named survives. **Rebuild**: it becomes Kavat's own. **Keep**: no overlap.

| Function | Today | Verdict | What to do |
| --- | --- | --- | --- |
| Theme and palettes | Hidden from the panel; offered by the wizard and the wallpaper panel; "Kavat Shell" is the default and the fallback | Remove | The shell only reads Kavat's palette; its palettes, Theme settings, `theme-mode-*` and `color-scheme-set` verbs leave the fork |
| Templates for other apps | Off and not drawn; `config-set` reaches them; five collide, the Hyprland one broken | Remove | The template engine, `templates-apply` and the Firefox host (`src/theme/firefox_theme/`) go |
| Idle and the ScreenSaver service | The shell's lock is off, but its idle manager and its `org.freedesktop.ScreenSaver` service (`src/dbus/idle/screensaver_service.cpp`) remain | Remove | hypridle is the only one; whether the shell takes the ScreenSaver name before it is **to verify** |
| Night light | Off the control center and the bar; its code, IPC and gamma (`src/system/gamma_service.h`) remain | Remove | `kavat-displays night` is the one |
| Setup wizard | Off, but `panel-open setup-wizard` and the launcher's `/pan` open it, and it writes the theme and the wallpaper | Remove | Kavat's first-run assistant takes its place |
| Dock, desktop widgets, corners | Kavat's panel now draws them, on a page of their own; the design has none of them | Remove | Out of the fork, with the page |
| Network extras | Location by `api.noctalia.dev`, now on Kavat Shell › Weather; the external IP's tooltip on the Network page; Google calendars through Noctalia's broker (`src/calendar/google_oauth.cpp:12`); Support Report | Remove | Out. Coordinates come from `kavat-theme`; calendars stay as CalDAV, ICS and folders |
| Languages | 29 translations; the shell follows `LANG` | Remove | English only |
| Leftovers | The desktop entry with Noctalia's tagline in the launcher (`dev.kavat.Shell.desktop`), some 32 `NOCTALIA_*` variables, now given to the hooks of the Hooks tab, the texts naming noctalia.dev, "Kavat Shell Greeter", the debug panel and widgets, the window switcher, the Niri and Umbriel pages | Remove | Out, or given Kavat's name where a person sees it |
| Settings window | Every door opens Kavat's panel, but for a plugin's settings and when the panel is not there | Rebuild | The two doors left open Kavat's panel or nothing; once nothing opens it, the window goes |
| Where the shell's settings are kept | Every change from Kavat's panel goes to the shell's state file, which wins for good and is in no history | Rebuild | The panel writes the shell's settings to a file in `~/.config/kavat-shell/`, read over the template, kept by the history |
| Look settings | The shell's scale, contrast, borders, shadows and transparency beside Kavat's own axes, on the same pages | Merge | `kavat-theme` writes them to the shell and the shell's copies leave the pages |
| Day and night | `kavat-theme`'s hours or sun and the night light's own hours; the shell's location beside `kavat-theme`'s latitude and longitude | Merge | One schedule and one location, read by the mode, the night light and the boot |
| Wallpaper | The shell's picker (`panel-open wallpaper`, `/pan`), the `/wall` provider, which sets the shell's own background, `wallpaper-random`, automation by `config-set` | Merge | Kavat's Wallpaper page and library are the one; the shell stays the painter |
| Palette from the wallpaper | Kavat's Python extractor beside the shell's generator | Merge | One engine: the shell's generator followed by `kavat-theme`'s contrast check |
| Power profile | A default tile of the control center, and a widget the Bar page offers, which change what Gamer sets (`packages/kavat-modes/modes/gamer.toml:6`) | Merge | They show and change the mode |
| Network, Bluetooth, sound | The shell's own network widget, still offered; the control center's tabs; the shell's groups on Kavat's pages | Merge | One widget, Kavat's; the quick tabs run through `kavat-network` and `kavat-sound` |
| Screenshots | `Print` is the shell's, with its page; the screen's text is apart, on `Shift+Print` (`/usr/lib/kavat/screen-text`) | Merge | The text recognition through the shell's `pipe_to_command`, on the same page |
| Bar | Drawn from the shell's settings; `kavat/remote:mark`, on the default bar, is missing from the list of widgets, so once taken off it cannot come back (`panel.luau:2540-2556`) | Merge | One list, with every widget of Kavat's and none that duplicates one |
| Safe mode | No Kavat palette, no plugins, Noctalia's settings window | Rebuild | Safe mode wears Kavat's factory theme and plugins |
| Notifications, OSD, clipboard, launcher, calendar, tray, password dialog | The only ones in the system, now with Kavat pages | Keep | |
| Plugins, hooks, dmenu, script widgets | A plugin host, event hooks, a themed picker for scripts, the `custom_button` and `text` widgets | Keep | Reuse them; the four `kavat/*` plugins cannot be turned off from the panel, but `msg plugins disable` still turns them off: lock them |

### What Kavat can reuse instead of building

- `kavat-shell theme <image> --scheme … --both -o palette.json` as the engine of "palette from the wallpaper".
- `kavat-shell dmenu` as a themed picker for scripts.
- The hooks (WallpaperChanged, SessionLocked, PowerProfileChanged and the rest).
- The script-backed bar widgets, `custom_button` and `text`.
- The screenshot tool's `pipe_to_command` for the screen's text.
- `offline_mode`, one switch for everything that could reach the network.
- The notification filter rules and the workspace alerts.

## 2. Kavat's own seams

| Seam | Where it shows | Fix |
| --- | --- | --- |
| Three prefixes | `kav`, `kavat`, `kavat-*`; `kavat set` (`kavat-conf`), `kav set` and `kavat theme set` change unrelated things | One tree, `kavat <noun> <verb>`, made from the command registry; `kav` stays as the short name of `kavat packages` |
| Several ways to set a value | `set k v` (`kavat-conf`, `kavat-theme`), `set k=v` (`kavat-boot-settings`, `kavat-login-settings`), `set <display> k=v` (`kavat-displays`), `option k v` (`kavat-wallpaper`), `every v` (`kavat-backup`), `auto on` (`kavat-mode`); some list with no argument, others with `list`; `delete` beside `remove` | The same verbs everywhere: `list`, `get`, `set <key> <value>`, `on`, `off`, `remove` |
| Tools outside `kavat` | `kavat` now has `ask`, `webapp`, `remote` and `keys`, but not `kavat-network`, `kavat-sound`, `kavat-boot-settings`, `kavat-login-settings`, `kavat-rollback`, `kavat-boot-once`, `kavat-rescue`, `kavat-voice`, `kavat-alerts` or `kavat-explain`; `_kavat` lacks `webapp`, `remote` and `keys`; `kav` has no completion | Everything under `kavat`, with completion made for all of it |
| Lists that disagree | `PAGES` in `panel.luau` has 34 pages, the palette's `/s` 32 (no Agent, no Skills), `_kavat` 22; the design says thirty-five | Made from the settings registry |
| Four file searches | `kavat-find`; the launcher's `/f`, its own `fd` and `plocate` capped at 20 with no text search and no preview (`palette/files.luau:10`); fzf-lua; zsh's own `FZF_*` commands | `kavat-find`'s sources behind all four |
| Eight ways back | `kav undo`, `kavat-rollback`, `kavat-history`, `kavat-displays undo`, Yazi's `V`, `kavat-backup restore`, the boot menu, and now the undo in Kavat's log; system snapshots are on no page | One Timeline (D66) |
| A footer that misleads | Undo always runs `kavat-history undo`, the last change of the home folder, whatever the page: on Boot, Packages, Privacy and Remote access, whose files are the system's, and on Sound, Notes and every page drawn from the shell's settings, whose files the history does not keep (`panel.luau:3590-3625`) | The registry says who owns each file, and the footer follows it |
| History with holes | The shell's state file; wallpaper, modes, network, displays, night light and sound are caught only by the ten-minute timer; an undo puts back only the theme, Hyprland and the shell (`kavat-history:52-57`) | Every writer records its change; an undo applies through the registry |
| Three ways to override | Your `~/.config/hypr/hyprland.lua` takes the place of the whole system file (`packages/kavat-hyprland/hyprland.lua:3-4`), though `monitors.lua`, `keys.lua` and `skills.lua` are already read over it; `kavat-conf` writes `hypridle.conf` whole (`kavat-conf:282-290`); Yazi's files reach only new users, through `/etc/skel` | Layered everywhere (D67) |
| Three languages, no shared code | Tools in Python, Bash and Rust, each with its own paths and its own way to reach Hyprland | One Rust crate, `kavat-core`; a tool moves to it when it is touched |
| The panel sends you away | 21 buttons open a terminal and the panel never hears back: Update, Check, Back up now, Add a VPN, Install Proton VPN, New mode, New project, the LACT and OpenSnitch installs, a web app, the browser's background, Kavat's log, the notes' list. None uses `kav`'s new way of asking for the password through polkit | Actions run in the page with their progress; a terminal only when asked for |
| Widgets that ask again and again | `kavat/notes:due` every 60 s, the modes, the remote mark and the network every 5 s; `kavatd` answers questions but tells nothing by itself (`agent/kavatd/core/serve.rs:1-3`) | `kavatd` sends the system's events (D62) |

**Bugs, fixed whatever is decided.**

- **A password in the history.** Kitty's remote-control password is kept in `~/.config/kitty/rc-pass` (`packages/kavat-kitty/remote-control:10`), inside `.config/kitty`, which `kavat-history` keeps; its exclusions (`kavat-history:37`) do not match the name, so the password is committed, goes into `kavat-history export` and is sent by `kavat-history push`. One line in the exclusions, and the password is made again once it is out of the history.
- Yazi's `g t` runs `plugin trash`, which is not shipped (`packages/kavat-files/keymap.toml:35`).
- `Alt+Shift`, which changes the keyboard (`hyprland.lua:137`), is not in `shortcuts.tsv`, so neither the Keybindings page nor `Super+/` shows it.
- The palette's `/n` searches `$HOME/Notes` and ignores `NB_DIR` (`palette/notes.luau:8`).
- The installer's Software page says of lazygit "Neovim opens it too" (`installer/branding/kavat/software.js:13`), but `<leader>gg`, which Endgame had, is not in `kavat-nvim`.
- Kitty takes `Ctrl+Shift+X` for `kavat-explain` in every window (`packages/kavat-kitty/kitty.conf:31`), so Neovim's marketplace, on the same keys (`editor/lua/kavat/keys.lua:88`), never opens inside Kitty. The map can be limited to the shell's windows with `--when-focus-on`, as line 26 does for the Claude panel.
- Kitty's own shortcuts are all on: `Ctrl+Shift+F`, `Ctrl+Shift+P` and `Ctrl+Tab` may never reach Neovim's VS Code keys either (**to verify**; `tests/editor.py` checks the keys inside Neovim, not through Kitty).
- `Super+M` closes Steam and leaves the session with no question.
- Safe mode's shell, above.

**Free keys**, for the new pieces. New shortcuts only take keys that were free. By `packages/kavat-hyprland/hyprland.lua` today: `Super` with C, G, H, I, K, L, O, R, W, X, Y or Z (`Super+A` is now the voice and `Super+Space` the agent); `Super` with F1 to F12, Tab, the grave key, comma, period, minus, equal, the brackets, semicolon, apostrophe, backslash, BackSpace, Delete, Home, End, PgUp, PgDn and Insert; `Super+Shift` with A, B, C, D, E, G, H, I, J, K, O, Q, R, T, U, W, X, Y or Z; every `Super+Ctrl` letter and every `Super+Alt` key. Endgame's full list is not in this repository: check a key against it before taking it, and remember that `~/.config/hypr/keys.lua` and `skills.lua` can take keys of their own.

## 3. The spine: registries

The structural fix is to stop writing the same knowledge in several places. Both halves of it already exist, each built for one consumer:

- **The agent's tools are a registry of commands.** `agent/kavatd/tools/*.toml`, one file to an area, declare each tool with its name, its description, its permission level, its timeout, its typed parameters and its command line, a list of arguments and never a line for a shell (`agent/kavatd/core/registry.rs`).
- **The shell's settings are a registry of settings.** `kavat-shell config settings-list` gives each one with its section, group, label, path, kind, value and options (`system-settings.patch`), and the panel draws pages from it.

Meanwhile, Kavat's own settings are placed by hand in `panel.luau`, and written by `kavat-conf`, which knows each file itself; the system's own commands are a list that `kavat` prints, which `help.commands` reads back (`agent/kavatd/agent-do:308`).

**The proposal (D60)** extends the two to the whole system, so that each thing is written once:

```toml
# /usr/share/kavat/settings/terminal.toml: the same shape as the shell's list, for Kavat's own
[cursor_shape]
title   = "Cursor shape"
page    = "terminal"
section = "Cursor"
type    = "choice"
values  = ["block", "beam", "underline"]
file    = "~/.config/kitty/kavat.conf"
line    = "cursor_shape {value}"     # how it is written
apply   = ["kitty", "@", "load-config"]
needs   = []                         # packages kav guarantees first
help    = "The shape of the text cursor in Kitty."
```

| Registry | Panel | `kavat` | Palette | Bar and rail | Guide | Handbook | History | Agent |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Settings (Kavat's and the shell's) | made from it | made from it | made from it | | | made from it | made from it | made from it |
| Commands (the agent's tools, grown) | reads it | made from it | made from it | reads it | made from it | made from it | | is it |
| Guides | | reads it | made from it | | made from it | made from it | | reads it |
| Events (D62) | reads it | | | made from it | reads it | | reads it | reads it |

- **The panel** draws Kavat's pages as it already draws the shell's, keeping by hand only its special controls: the displays' arrangement, the wallpaper library, the lists of devices.
- **`kavat-conf`** becomes a generic writer that reads the registry; `kavat set terminal.cursor_shape beam` completes keys and values; the palette's `/s` finds settings, not only pages, and "cursor beam" typed there sets it, with undo.
- **The history** labels each change and undoes it through `apply`. `needs` is the design's "guaranteed dependencies", which still waits.
- **The commands**: each tool's file gains the words a person types (`kavat theme set mode`) and an optional key. `kavat` dispatches and completes from it, the palette's commands, the browser's console and Neovim's palette read it, the man pages and the Handbook are made from it, and `help.commands` reads it instead of `kavat`'s printed list.
- **Until the panel is made from it**, a test checks that `PAGES`, `/s`, `_kavat` and the design agree.

**Events (D62).** `kavatd` answers one question at a time over its socket and tells nothing by itself. It is the place to hold the system's state and say when it changes: the mode, the theme, the project and the app in focus, a CI result, a recording, the VPN. Widgets subscribe instead of asking every few seconds, the Guide follows the focus, the rail's badges arrive, and Kavat's own alerts use the same stream.

## 4. Projects as workspaces

**Today.** `kavat-project` (`packages/kavat-shell-config/kavat-project`, unchanged since the first reading; the agent calls it too, `agent/kavatd/agent-do:207`) reads `~/.config/kavat/projects/<name>.toml`: a folder, an optional workspace and `open`, a list of `terminal`, `editor`, `files`, `browser` or any command. Each part is a window of its own, tiled. Any other command runs with `sh -c` and no terminal, its output thrown away. Nothing is on demand, a part that was closed is not opened again, and what is open is forgotten at a restart. Kitty's remote control is on since the editor's Claude panel: with a password, for `launch`, `focus-window`, `resize-window`, `close-window` and `ls` only (`packages/kavat-kitty/kitty.conf:17-19`).

**Approved on 7 December 2026 (D63).** A project is a place: a workspace with a rail on the left, as Rex has it.

```toml
# ~/.config/kavat/projects/lanequarters.toml
folder    = "~/Projects/lanequarters"
workspace = 3
notebook  = "lanequarters"     # its open tasks show on the rail

tabs = [
  { name = "Editor",   run = "nvim .",            pin = true },
  { name = "Claude",   run = "claude --continue", pin = true },
  { name = "Actions",  run = "kavat-ci",          pin = true },
  { name = "Docker",   run = "lazydocker",        pin = true },
  { name = "Git",      run = "lazygit" },           # on demand: listed dim, started when pressed
  { name = "Database", run = "psql $DATABASE_URL" },
]
services = [ { name = "web", run = "pnpm dev", port = 3000 } ]   # user units: they survive the window
windows  = [ { name = "Web", open = "browser http://localhost:3000" } ]
```

- **Pinned tabs** start with the project and stay; **on-demand tabs** are listed dim and start when pressed. Today's `open = [...]` is still read, as pinned tabs, so the agent's use of it keeps working.
- **Services** run as user units, `systemd-run --user --unit=kavat-<project>-<name>` in the project's folder: they survive closing the window, show on the rail with their port, their log opens as a tab when pressed, and Gamer stops them with the rest of what it stops.
- **Windows** open with the project, and the rail focuses them.
- **In Neovim**, `:Kavat tool lazygit` opens a tab of the project as a float, toggleterm's; `<leader>gg` is lazygit again, as the installer already says.
- **`kavat-project new`** reads the folder and proposes the tabs: `docker-compose.yml` brings Docker, `.github/workflows/` brings Actions, `package.json` its dev script as a service.
- **`kavat-ci`**, for Actions: a screen in Rust and ratatui, like `kav`'s, over `gh`: the repository's runs by branch (`gh run list --json`), the failing step's log (`gh run view --log-failed`), rerun (`gh run rerun --failed`), open in the browser, `w` to watch a run to the end with a notification when it does, and the badge on the rail and the bar.

**How the rail is built.** You chose the rail on 7 December 2026, after weighing Kitty's own tabs on top as the cheaper way. There are three ways to build it; the first is the one the design takes, and the second is its fallback.

1. **The rail is the shell's.** Kavat Shell draws the rail as a vertical bar on the left while a project's workspace is in focus. The project has one Kitty window, started with `--single-instance --instance-group <project>`, its own socket and `tab_bar_style hidden`; a Kitty watcher (Kitty's `watcher` option) tells the rail about tabs, titles and focus, and the rail switches tabs and starts the on-demand ones by remote control. The password's list of allowed actions gains `focus-tab` and `set-tab-title`, and tools set their badge with `kavat-project badge <tab> <text> [ok|warn|error]`. Whether the shell's bars can already be shown for one workspace, or need a patch like `arrange.patch`, is **to verify** in its source.
2. **Fork Kitty.** A left tab bar inside Kitty itself: everything in one window, exactly like Rex. Kitty's tab bar is on the top or the bottom only (`tab_bar_edge`; **to verify** against the snapshot's Kitty), so this is a permanent fork of a large C and Python program, rebased on every release, for one feature.
3. **Zellij with a Kavat plugin.** Layouts, floating panes and sessions that survive the window, built in. Not chosen: one more layer of keys over Neovim's VS Code keys, and as far as is known it does not pass Kitty's image protocol, which the notes, the albums and Yazi's previews use.

**Test.** `tests/projects.py`: open a project, check the rail lists its tabs, press an on-demand tab and see it start, close the window and see the service still answer on its port, and set a badge.

## 5. Kavat Guide

**Approved on 7 December 2026 (D64).** `Super+/`, which opens the Keybindings page today (`hyprland.lua:311`), grows into a guide for the app in front of you: a floating window over the focused app that knows which app that is and what you are doing in it. On the `es` keyboard `/` is `Shift+7`, and `Super+Shift+7` moves a window to workspace 7, so the Guide also takes `Super+F1`, which is free (**to verify** on the PC with `es`).

- **The window**: a Kitty window of class `kavat-guide`, floated by a Hyprland rule over the right third of the focused window, running `kavat-guide`, a Rust and ratatui program like `kav`'s screen. It follows focus.
- **Which app**: Hyprland's focused window; inside Kitty, the foreground process of the focused Kitty window (`kitty @ ls`, already allowed); inside Neovim, its mode and the buffer's filetype through its server socket.
- **Four tabs.**
  - **Keys**, read from the app's own configuration, never typed by hand: the desktop's from `kavat-keys`, which already knows the keys you changed (the agent's `help.shortcuts` reads it too); Kitty's maps, zsh's `bindkey`, Neovim's own keymaps, Yazi's `keymap.toml` over its defaults, lazygit's and lazydocker's `config.yml` over theirs, and the Kavat screens' own tables, which `kav`, the notes, `kavat-find`, `kavat-ci` and the Guide print with `--keys --json`.
  - **Do**: "how do I…", each recipe a task and its keys.
  - **Learn**: lessons in a practice copy (below).
  - **Ask**: the question goes to Kavat with the app in focus, as `kavat ask` does, and Kavat answers from the same pack and your configuration. `kavat-explain`, on `Ctrl+Shift+X` in Kitty, already explains a terminal's last error the same way.
- **Lessons** are the interactive part. A lesson builds a throwaway repository or folder in `$XDG_RUNTIME_DIR/kavat-guide/`, opens the real app beside the Guide (`kitty @ launch`, already allowed), and checks each step by the state it leaves, every second, the way `vimtutor` or Rustlings do: nothing is ticked until it was really done. A hint comes after twenty seconds. Progress is kept in `~/.local/state/kavat/guide/`. A step that has to know where you are inside the app, such as which lazygit panel has the focus, reads the app's screen with `kitty @ get-text --ansi`, which the password's list would have to allow (**to verify** app by app).

```toml
# /usr/share/kavat/guides/lazygit/lessons/stage-a-hunk.toml
title   = "Stage part of a file"
minutes = 3
setup   = "scenario/two-hunks.sh"   # makes the practice repository
open    = "lazygit"

[[step]]
say   = "Go to the Files panel."
keys  = ["2"]
check = "guide focus-panel Files"

[[step]]
say   = "Stage only the second hunk of date.ts."
keys  = ["Enter", "↓", "Space"]
check = "git diff --cached -U0 | grep -c '^@@' | grep -qx 1"
hint  = "Enter opens the file's hunks; Space stages the one under the cursor."

[[step]]
say   = "Commit it."
keys  = ["c"]
check = "git log -1 --format=%s | grep -q ."
```

- **A pack** is a folder: `guide.toml` (how the app is recognised, by window class or process name, and where its keys come from), `recipes.md` (each heading a task, its body the keys) and `lessons/`. The system's are in `/usr/share/kavat/guides/`, yours in `~/.config/kavat/guides/`.
- **Where packs come from**: one package, `kavat-guides`, carries all of them; a pack shows when its app is installed, so `kav install lazygit` finds its pack already there. The first ones: the desktop, Kitty, zsh's keys, `kavat-nvim`, Yazi, `kav`, the notes, `kavat-find`, lazygit, lazydocker, btop, `gh`, `kavat-ci` and Claude Code.
- **An app with no pack**: `kavat guide draft <app>` drafts its Keys from its `--help`, its man page and its keymap file, marked unverified until a lesson of it passes.
- **Test.** `tests/guide.py`: open lazygit in a practice repository, press `Super+/`, check the Guide names lazygit, send a lesson's keys and check each step is ticked; then focus Neovim and check the Guide changed with it.

## 6. The Kavat Handbook

Nothing of the documentation reaches the installed system: no package installs `README.md` or `docs/`, there is no `/usr/share/doc/kavat`, no Kavat tool has a man page, and `kavat help` prints its own header. The help in the system is the notes inside the settings pages and the agent's `help.shortcuts` and `help.commands`.

**The proposal (D65).** One handbook, written once and shown everywhere.

- **It is built** with the packages, in a `kavat-handbook` package, from a few hand-written pages in a new `docs/handbook/` (what a mode is, how the theme works, what to do when the desktop does not start) and from the registries: each setting's page from its entry, each command's from its definition, each app's keys and recipes from its pack, the desktop's shortcuts from `kavat-keys`. Most of it is the system describing itself, so it cannot fall behind.
- **Its pictures** are the ones the virtual-machine tests take, copied into its source by a tool after a test run, so they show the real system; until then, the mockup's screenshots.
- **The generator** is mdBook, in Arch's repositories; its search index is a JavaScript file, so the search should work offline from `file://` (**to verify**). Its style sheet is a `kavat-theme` template.
- **Where it shows**: installed in `/usr/share/doc/kavat/handbook/`; `kavat help <topic>` opens it at that page in Kavat Browser; `/h` in the palette searches it with the settings and the recipes; every settings page has a `?` that opens its entry; and the man pages come from the command registry.
- **Kavat reads it**: the agent's memory may read "the system's documents" (`agent/PLAN.md`); the Handbook is what those documents are.

## 7. Ideas beyond the request

Asked to dream, these came out. Two became decisions, D62 (`kavatd` tells) and D66 (the Timeline); the rest are a catalogue: any of them becomes a point of `docs/PENDING.md` when you ask for it.

- **Each project wears its accent.** The rail, the window border, the prompt's mark and the browser's frame take the project's colour: a theme profile with a rule "while this project is in focus".
- **Learn Kavat in ten minutes.** The first-run assistant is a lesson on the desktop itself, checked through Hyprland: move a window, open the palette, switch mode, find a file.
- **Your history teaches you.** The Guide notices the long way in your shell history, `git rebase -i` four times this week, and offers the three-minute lazygit lesson. Local, and off until turned on.
- **One look for every Kavat screen.** `kav`, the notes, the Guide, `kavat-ci`, `kavat-find` and `kavat-top` share one Rust crate for their screens: the same tabs, `?`, mouse, the keys along the bottom, and the theme followed live.
- **Keys that agree across apps.** The registries know every layer's keys, so one view shows the same action in every app, and conflicts are caught across Hyprland, Kitty, zsh, Neovim, Yazi and the browser.
- **Development status where you look.** The CI result of the project in focus on the bar, a notification with Rerun and Open when your push ends, reviews waiting, and the ports each project holds on its rail, with `port-kill` a right click away.
- **A doctor for the whole system.** `kavat doctor` gathers `kav doctor`'s checks with the theme's, the shell's (a key of the state file shadowing the template, a `kavat/*` plugin turned off), missing guide packs and failed services, and fixes what it can.
- **Settings you can type.** "gap 10" or "cursor beam" in the palette sets it, with undo, because the registry knows every setting's values.

## 8. Order of work

The plan starts where `docs/PROGRESS.md` leaves the work: after the rest of `kavat-top`. Each step ends when its tests pass, and the existing suite keeps passing at each one.

1. **Clear the ground** (D58, D59 and the bugs of section 2).
   - Remove from the fork, as patches in `packages/kavat-shell/`, every Remove row of section 1, one patch per function so that each can be kept on its own. Close the two doors left to the settings window.
   - The shell's settings written to a file of `~/.config/kavat-shell/`, read over the template and kept by `kavat-history`; `sync_color_scheme` off; every axis of `kavat-theme` written to the shell and the shell's copies off the pages; `shell.lang = "en"`.
   - Safe mode's seed; the bugs, the password in the history first.
   - Tests: `tests/theme.py` checks that a change from the panel lands in the file the history keeps; `tests/safemode.py` checks that the shell of safe mode wears Kavat's palette and has its panel.
2. **Lay the spine** (D60, D61, D62, D66, D67).
   - The settings registry, the shell's list and Kavat's own in one shape; the panel's pages made from it, page by page; `kavat-conf` reading it.
   - The command registry, grown from the agent's tools; `kavat <noun> <verb>` with every tool under it and completion for all of it, `kav`'s included.
   - `kavat-core`; `kavatd` sending events; the widgets moved from asking to listening.
   - The Timeline page and `kavat undo`.
   - Layered configuration: Hyprland's configuration split as the design promised, `hypridle` and Yazi brought up to date by migrations.
   - Tests: the registry and every list made from it agree; `kavat undo` takes back a change of each kind.
3. **Live in projects** (D63).
   - The project file with tabs, services and windows; the rail in the shell; Kitty's watcher and the two actions more; badges.
   - `kavat-ci`; services as user units; `:Kavat tool` and `<leader>gg` in Neovim.
   - Test: `tests/projects.py`.
4. **Teach** (D64, D65).
   - `kavat-guide` on `Super+/` and `Super+F1`: Keys and Do first, then Learn with its checks, then Ask; the `kavat-guides` package with the first packs; `kavat guide draft`.
   - The Handbook, the man pages, `kavat help` and `/h`.
   - Tests: `tests/guide.py`; the Handbook builds with no broken link.

Each piece built adds its lines to `docs/MANUAL-TESTS.md`, as the others do.

## 9. To verify on the PC

- Who owns `org.freedesktop.ScreenSaver` in a session (`busctl --user status org.freedesktop.ScreenSaver`): if the shell takes it before hypridle, a video playing in the browser may not keep the screen from locking.
- What safe mode's shell looks like, as the code suggests: Noctalia's palette, no plugins, Noctalia's settings window.
- An installation with a Spanish locale: the shell in Spanish.
- Whether Kitty's own `Ctrl+Shift+F`, `Ctrl+Shift+P` and `Ctrl+Tab` reach Neovim.
- Whether `Super+/` can be pressed on the `es` keyboard.
- Whether the shell's bars can be shown for one workspace, for the rail; whether mdBook's search works from `file://`; Kitty's `tab_bar_edge` values in the snapshot.

## 10. The decisions

D63 and D64 are approved and in the design document. The other eight are in [`docs/PENDING.md`](../docs/PENDING.md), each with its recommendation and what happens if the answer is no:

- **D58**, one owner per function: Noctalia's duplicates leave the fork.
- **D59**, the shell's look and settings come from Kavat's files.
- **D60**, the registries of settings and of commands, grown from the two that exist.
- **D61**, one grammar for `kavat`, and a shared Rust core.
- **D62**, `kavatd` tells the system's events.
- **D63**, projects as workspaces with a rail, and `kavat-ci`: approved on 7 December 2026.
- **D64**, Kavat Guide: approved on 7 December 2026.
- **D65**, the Kavat Handbook.
- **D66**, the Timeline.
- **D67**, layered configuration for every app.
