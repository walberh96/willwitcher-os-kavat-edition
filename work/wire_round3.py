#!/usr/bin/env python3
"""Wire the third round: the palette, the Projects and Privacy pages, the screenshot with
text, the lights, and Flatpak and the per-app firewall among the installer's programs."""


def edit(path, pairs):
    text = open(path).read()
    for old, new in pairs:
        assert old in text, (path, old[:70])
        text = text.replace(old, new, 1)
    open(path, 'w').write(text)


edit('packages/kavat-settings/PKGBUILD', [
    ('''  cp -r "$startdir/settings" "$pkgdir/usr/share/kavat/shell-plugins/settings"''',
     '''  cp -r "$startdir/settings" "$pkgdir/usr/share/kavat/shell-plugins/settings"
  cp -r "$startdir/palette" "$pkgdir/usr/share/kavat/shell-plugins/palette"'''),
])
edit('themes/templates/shell/kavat-theme.toml', [
    ('enabled     = ["kavat/settings", "kavat/modes"]', 'enabled     = ["kavat/settings", "kavat/modes", "kavat/palette"]'),
])
edit('themes/PKGBUILD', [('pkgrel=21', 'pkgrel=22')])

# the screenshot whose text is copied: Shift+Print, with the recognition done on the machine
edit('packages/kavat-hyprland/hyprland.lua', [
    ('''hl.bind(mod .. " + SHIFT + P", hl.dsp.exec_cmd("hyprpicker -a"))''',
     '''hl.bind(mod .. " + SHIFT + P", hl.dsp.exec_cmd("hyprpicker -a"))
-- a region of the screen, read: its text goes to the clipboard
hl.bind("SHIFT + Print", hl.dsp.exec_cmd("/usr/lib/kavat/screen-text"))'''),
])
edit('packages/kavat-hyprland/shortcuts.tsv', [
    ('Super+B\tBrowser\tApps\n', 'Super+B\tBrowser\tApps\nShift+Print\tCopy the text of a region of the screen\tCapture\n'),
])
edit('packages/kavat-hyprland/PKGBUILD', [
    ("source=('hyprland.lua' 'hypridle.conf' 'shortcuts.tsv' 'kavat-displays')", "source=('hyprland.lua' 'hypridle.conf' 'shortcuts.tsv' 'kavat-displays' 'screen-text')"),
    ("sha256sums=('SKIP' 'SKIP' 'SKIP' 'SKIP')", "sha256sums=('SKIP' 'SKIP' 'SKIP' 'SKIP' 'SKIP')"),
    ('''  install -Dm755 kavat-displays "$pkgdir/usr/bin/kavat-displays"''',
     '''  install -Dm755 kavat-displays "$pkgdir/usr/bin/kavat-displays"
  install -Dm755 screen-text "$pkgdir/usr/lib/kavat/screen-text"'''),
    ("'kavat-browser' 'kav'", "'kavat-browser' 'kav' 'tesseract' 'tesseract-data-eng' 'tesseract-data-spa'"),
])

edit('installer/branding/kavat/software.js', [
    ('''        { pkg: "lact", name: "LACT", what: "the graphics card's fan curve and power limit" },''',
     '''        { pkg: "lact", name: "LACT", what: "the graphics card's fan curve and power limit" },
        { pkg: "openrgb", name: "OpenRGB", what: "the lights of the keyboard and the tower, in the theme's accent" },'''),
    ('''    { name: "Office", programs: [''',
     '''    { name: "System", programs: [
        { pkg: "flatpak", name: "Flatpak", what: "programs kept apart from the base system" },
        { pkg: "opensnitch", name: "OpenSnitch", what: "asks the first time a program reaches the network" },
    ] },
    { name: "Office", programs: ['''),
])

path = 'packages/kavat-settings/settings/panel.luau'
text = open(path).read()
for old, new in [
    ('''  { id = "projects", name = "Projects", waits = "the projects" },''', '''  { id = "projects", name = "Projects" },'''),
    ('''  { id = "privacy", name = "Privacy & network", waits = "the privacy page" },''', '''  { id = "privacy", name = "Privacy & network" },'''),
    ('local due = "…"\n', 'local due = "…"\nlocal projects = {}  -- each: name, folder, workspace, open\n'
     'local project_name = ""\nlocal privacy = { firewall = "", doors = {}, opensnitch = "", vpn = "" }\n'),
    ('''local function mode_does(...)''',
     '''local function read_projects()
  noctalia.runAsync({ "kavat-project" }, function(result)
    projects = {}
    for mark, name, folder, workspace in result.stdout:gmatch("([* ]) ([^\\t\\n]+)\\t([^\\t\\n]*)\\t([^\\n]*)") do
      projects[#projects + 1] = { name = name, folder = folder, workspace = workspace, open = mark == "*" }
    end
    render()
  end)
end

local function read_privacy()
  noctalia.runAsync("echo \\"firewall $(systemctl is-active kavat-firewall 2>/dev/null)\\"; echo \\"opensnitch $(systemctl is-active opensnitchd 2>/dev/null)\\"; "
    .. "echo \\"vpn $(kavat-mode vpn 2>/dev/null)\\"; cat /etc/kavat/firewall.d/*.nft 2>/dev/null | grep '^add rule' | sed 's/^add rule inet kavat_firewall in /door /'", function(result)
    local found = { firewall = "", doors = {}, opensnitch = "", vpn = "" }
    for line in result.stdout:gmatch("[^\\n]+") do
      local name, value = line:match("^(%S+) ?(.*)$")
      if name == "door" then
        found.doors[#found.doors + 1] = value
      elseif name then
        found[name] = value
      end
    end
    privacy = found
    render()
  end)
end

local function mode_does(...)'''),
    ('''local function pages_backup()''',
     '''local function pages_projects()
  local list = {}
  for _, project in ipairs(projects) do
    list[#list + 1] = ui.row({ key = "project-" .. project.name, gap = 10, align = "center", padding = 10, radius = 8, fill = "surface_container" }, {
      ui.column({ gap = 2, flexGrow = 1 }, {
        ui.label({ text = project.name, fontWeight = "bold" }),
        ui.label({ text = project.folder .. (project.workspace ~= "" and ("  ·  workspace " .. project.workspace) or ""), fontSize = 12, color = "on_surface_variant", maxWidth = 380 }),
      }),
      ui.button({ text = project.open and "Go to it" or "Open", controlSize = "sm", variant = "primary", onClick = function()
        noctalia.runAsync({ "kavat-project", "open", project.name })
        panel.close()
      end }),
      ui.button({ text = "Edit", controlSize = "sm", variant = "outline", onClick = function()
        noctalia.runInTerminal("kavat-project edit " .. project.name)
        panel.close()
      end }),
    })
  end
  if #list == 0 then
    list[1] = note("No project yet.")
  end
  return { title = "Projects", sub = "a whole workspace, saved and reopened", file = "~/.config/kavat/projects/", left = {
    section("Your projects"),
    ui.column({ gap = 6 }, list),
  }, right = {
    section("A new one"),
    row("Name", ui.input({ key = "project-name", placeholder = "letters, digits, - and _", controlSize = "sm", flexGrow = 1, value = project_name,
      onChange = function(text) project_name = text end })),
    ui.row({ gap = 8 }, { ui.button({ text = "Make it, for a folder", variant = "outline", controlSize = "sm", onClick = function()
      if trim(project_name):match("^[%w][%w._-]*$") then
        -- the folder is chosen in Yazi; the project is made for the one it is left in
        noctalia.runInTerminal("cd ~ && folder=$(mktemp) && yazi --cwd-file \\"$folder\\" && kavat-project new " .. trim(project_name) .. " \\"$(cat \\"$folder\\")\\"; echo; read -r -n 1 -s -p 'Any key closes.'")
        panel.close()
      else
        said = "A project's name is letters, digits, - and _."
        render()
      end
    end }) }),
    note("Yazi opens to choose the folder: go into it and leave with q. A project opens a terminal and the editor in its folder, on a workspace of its own; its file says what else: files, the browser with a profile of its own, or any command."),
    note("In the launcher, /pr lists the projects. `kavat project open <name>` does the same from a terminal."),
  } }
end

local function pages_privacy()
  local doors = {}
  for _, door in ipairs(privacy.doors) do
    doors[#doors + 1] = ui.label({ text = door, fontFamily = "JetBrains Mono", fontSize = 12 })
  end
  if #doors == 0 then
    doors[1] = note("None: nothing from outside reaches this machine but the answers to what it asked for.")
  end
  local asking = privacy.opensnitch == "active"
  return { title = "Privacy & network", sub = "what comes in, what goes out", file = "/etc/kavat/firewall.d/", left = {
    section("Firewall"),
    row("Everything incoming", ui.label({ text = privacy.firewall == "active" and "closed" or "NOT closed: the firewall is off", fontFamily = "JetBrains Mono", fontSize = 12,
      color = privacy.firewall == "active" and "on_surface" or "error" })),
    section("Doors you opened"),
    ui.column({ gap = 4 }, doors),
    note("A door is a line in a file of /etc/kavat/firewall.d/, as `add rule inet kavat_firewall in tcp dport 22 accept`, and then `sudo systemctl restart kavat-firewall`."),
  }, right = {
    section("Programs that reach the network"),
    row("Ask the first time", ui.label({ text = asking and "on · OpenSnitch" or "off", fontFamily = "JetBrains Mono", fontSize = 12 })),
    ui.row({ gap = 8 }, {
      asking and ui.button({ text = "Open its rules", variant = "outline", controlSize = "sm", onClick = function()
        noctalia.runAsync("setsid -f opensnitch-ui > /dev/null 2>&1")
        panel.close()
      end }) or ui.button({ text = "Turn it on", variant = "outline", controlSize = "sm", onClick = function()
        noctalia.runInTerminal("kav install opensnitch && sudo systemctl enable --now opensnitchd && (setsid -f opensnitch-ui > /dev/null 2>&1); echo; read -r -n 1 -s -p 'Any key closes.'")
        panel.close()
      end }),
    }),
    note("OpenSnitch asks the first time a program wants to reach the network, and keeps your answer as a rule. It is not on as the system comes: it asks often at first."),
    section("Incognito"),
    row("VPN", ui.label({ text = privacy.vpn ~= "" and privacy.vpn or "none chosen", fontFamily = "JetBrains Mono", fontSize = 12 })),
    note("In Incognito mode everything goes out through this VPN and nothing goes out when it drops. It is chosen on the Modes page."),
    section("Not built yet"),
    note("Who used the microphone, the camera and the screen, and encrypted DNS."),
  } }
end

local function pages_backup()'''),
    ('''backup = pages_backup, gpu = pages_gpu, browser = pages_browser,''', '''backup = pages_backup, gpu = pages_gpu, browser = pages_browser, projects = pages_projects, privacy = pages_privacy,'''),
    ('''  elseif id == "browser" then
    read_browser()''', '''  elseif id == "browser" then
    read_browser()
  elseif id == "projects" then
    read_projects()
  elseif id == "privacy" then
    read_privacy()'''),
]:
    assert old in text, old[:70]
    text = text.replace(old, new, 1)
open(path, 'w').write(text)
print('wired')
