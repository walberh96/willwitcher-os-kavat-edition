#!/usr/bin/env python3
"""Wire the browser into the desktop: its key, the modes, the installer's list and the settings page."""


def edit(path, pairs):
    text = open(path).read()
    for old, new in pairs:
        assert old in text, (path, old[:70])
        text = text.replace(old, new, 1)
    open(path, 'w').write(text)


edit('packages/kavat-hyprland/hyprland.lua', [
    ('''hl.bind(mod .. " + E", hl.dsp.exec_cmd(files))''',
     '''hl.bind(mod .. " + E", hl.dsp.exec_cmd(files))
hl.bind(mod .. " + B", hl.dsp.exec_cmd("kavat-browser"))'''),
])
edit('packages/kavat-hyprland/shortcuts.tsv', [
    ('Super+E\tFiles\tApps\n', 'Super+E\tFiles\tApps\nSuper+B\tBrowser\tApps\n'),
])
edit('packages/kavat-hyprland/PKGBUILD', [
    ("'kavat-backup' 'kav'", "'kavat-backup' 'kavat-browser' 'kav'"),
    ('pkgrel=16', 'pkgrel=17'),
])

# Incognito hides the browser's windows that were open, and brings them back on leaving
edit('packages/kavat-modes/modes/incognito.toml', [
    ('''# false: the terminal keeps no history, and the clipboard is emptied on leaving''',
     '''# true: the browser's windows that are open are put out of sight until the mode is left;
# the windows it opens while in the mode are private ones, which is the browser's own doing
hide_browser = true
# false: the terminal keeps no history, and the clipboard is emptied on leaving'''),
])
edit('packages/kavat-modes/kavat-mode', [
    ('''    if mode.get('pause_wallpaper'):
        run('kavat-wallpaper', 'pause')
        undo['wallpaper'] = True''',
     '''    if mode.get('pause_wallpaper'):
        run('kavat-wallpaper', 'pause')
        undo['wallpaper'] = True
    if mode.get('hide_browser'):
        hidden = []
        for window in windows():
            if window.get('class') == 'kavat-browser' and not str(window.get('workspace', {}).get('name', '')).startswith('special'):
                hyprctl('dispatch', 'movetoworkspacesilent', f'special:kavat-hidden,address:{window["address"]}')
                hidden.append([window['address'], window['workspace']['name']])
        if hidden:
            undo['browser'] = hidden'''),
    ('''    if undo.get('wallpaper'):
        run('kavat-wallpaper', 'resume')''',
     '''    if undo.get('wallpaper'):
        run('kavat-wallpaper', 'resume')
    for address, workspace in undo.get('browser', []):
        hyprctl('dispatch', 'movetoworkspacesilent', f'{workspace},address:{address}')'''),
    ('''def tell(text):''',
     '''def hyprctl(*arguments):
    """Hyprland's answer; from outside the session it is asked by its number."""
    return run('hyprctl', *arguments) or run('hyprctl', '--instance', '0', *arguments)


def windows():
    try:
        return json.loads(hyprctl('clients', '-j') or '[]')
    except ValueError:
        return []


def tell(text):'''),
    ('''    if mode.get('pause_wallpaper'):
        lines.append('A video background is paused')''',
     '''    if mode.get('pause_wallpaper'):
        lines.append('A video background is paused')
    if mode.get('hide_browser'):
        lines.append('The browser opens private windows; the ones that were open are hidden until you leave')'''),
])
edit('packages/kavat-modes/modes/gamer.toml', [
    ('''# true: a video that plays as the background is stopped where it is''',
     '''# The browser puts the tabs that are not in view to sleep by itself when this mode is
# entered: it is told of the mode, and nothing is asked of it here.
# true: a video that plays as the background is stopped where it is'''),
])
edit('packages/kavat-modes/PKGBUILD', [('pkgrel=3', 'pkgrel=4')])

edit('installer/branding/kavat/software.js', [
    ('''        { pkg: "firefox", name: "Firefox", what: "the browser, until Kavat Browser is here" },
        { pkg: "chromium", name: "Chromium", what: "for what only works there" },''',
     '''        { pkg: "firefox", name: "Firefox", what: "a second browser, beside Kavat Browser, which comes with the system" },'''),
])
edit('installer/PKGBUILD', [('pkgrel=14', 'pkgrel=15')])

path = 'packages/kavat-settings/settings/panel.luau'
text = open(path).read()
for old, new in [
    ('''  { id = "browser", name = "Browser", waits = "the browser" },''', '''  { id = "browser", name = "Browser" },'''),
    ('local due = "…"\n', 'local due = "…"\nlocal browser = { default = "", widevine = "", commands = "0" }  -- what the browser page shows\n'),
    ('''local function mode_does(...)''',
     '''local function read_browser()
  noctalia.runAsync("echo \\"default $(xdg-settings get default-web-browser 2>/dev/null)\\"; "
    .. "echo \\"widevine $(sed -n 's/.*\\"version\\": *\\"\\\\([^\\"]*\\\\)\\".*/\\\\1/p' /usr/lib/chromium/WidevineCdm/manifest.json 2>/dev/null | head -n 1)\\"; "
    .. "echo \\"commands $(grep -c '^\\\\[\\\\[command\\\\]\\\\]' ~/.config/kavat/browser/commands.toml 2>/dev/null)\\"", function(result)
    local found = { default = "", widevine = "", commands = "0" }
    for line in result.stdout:gmatch("[^\\n]+") do
      local name, value = line:match("^(%S+) ?(.*)$")
      if name then
        found[name] = value
      end
    end
    browser = found
    render()
  end)
end

local function mode_does(...)'''),
    ('''local function pages_backup()''',
     '''local function pages_browser()
  local ours = browser.default == "kavat-browser.desktop"
  local open = function(address)
    return function()
      noctalia.runAsync({ "kavat-browser", address })
      panel.close()
    end
  end
  return { title = "Browser", sub = "Kavat Browser · Chromium, made the system's own", file = "~/.config/kavat/browser/commands.toml", left = {
    section("The browser"),
    row("Opens links", ui.row({ gap = 8, align = "center", flexGrow = 1 }, {
      ui.label({ text = ours and "Kavat Browser" or (browser.default ~= "" and browser.default or "nothing chosen"), fontFamily = "JetBrains Mono", fontSize = 12, flexGrow = 1 }),
      ui.button({ text = "Make it the default", variant = "outline", controlSize = "sm", enabled = not ours and not busy, onClick = function()
        noctalia.runAsync({ "xdg-settings", "set", "default-web-browser", "kavat-browser.desktop" }, function() read_browser() end)
      end }),
    })),
    ui.row({ gap = 8 }, {
      ui.button({ text = "Open it", variant = "primary", controlSize = "sm", onClick = function() noctalia.runAsync("kavat-browser"); panel.close() end }),
      ui.button({ text = "Its own settings", variant = "outline", controlSize = "sm", onClick = open("chrome://settings") }),
    }),
    note("Super+B opens it. In Incognito mode every window it opens is a private one, and the ones that were open are hidden until the mode is left; in Gamer the tabs out of view go to sleep."),
    section("Command console"),
    row("Yours", ui.label({ text = browser.commands .. " in the file below", fontFamily = "JetBrains Mono", fontSize = 12 })),
    note("Ctrl+Shift+K opens the console in the browser: type to find a command, Enter runs it. Your own are in the file at the foot of this page, each a name and an address to open or a command to run. `kavat-browser command \\"zen mode\\"` asks the open browser for one from outside."),
  }, right = {
    section("Shield"),
    note("Ads and trackers are blocked from the first start by uBlock Origin Lite, with its lists inside: it needs no network to work. Its switch for each site and its lists are in its own page."),
    ui.row({ gap = 8 }, {
      ui.button({ text = "The blocker's settings", variant = "outline", controlSize = "sm", onClick = open("chrome-extension://emgekdnmdmmklopagkgldbpfppgfgfhi/dashboard.html") }),
    }),
    section("Notes"),
    note("Ctrl+Shift+S, or the right button's \\"Save to the notes\\", keeps the page as a note with what is selected as a quote, tagged #clip. In Incognito nothing is saved."),
    section("Protected video"),
    row("Widevine", ui.label({ text = browser.widevine ~= "" and browser.widevine or "not installed", fontFamily = "JetBrains Mono", fontSize = 12 })),
    note("Netflix, Prime Video, Disney+ and Spotify play through it, at 720p at most, as in any browser on Linux."),
  } }
end

local function pages_backup()'''),
    ('''  bar = bar, modes = pages_modes, backup = pages_backup, gpu = pages_gpu,''', '''  bar = bar, modes = pages_modes, backup = pages_backup, gpu = pages_gpu, browser = pages_browser,'''),
    ('''  elseif id == "gpu" then
    read_gpu()''', '''  elseif id == "gpu" then
    read_gpu()
  elseif id == "browser" then
    read_browser()'''),
]:
    assert old in text, old[:70]
    text = text.replace(old, new, 1)
open(path, 'w').write(text)
edit('packages/kavat-settings/PKGBUILD', [('pkgrel=9', 'pkgrel=10')])
print('wired')
