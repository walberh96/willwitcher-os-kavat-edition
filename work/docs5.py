#!/usr/bin/env python3
"""The design and the manual tests: the GPU page, built on 15 November 2026."""


def edit(path, pairs):
    text = open(path).read()
    for old, new in pairs:
        assert old in text, (path, old[:70])
        text = text.replace(old, new, 1)
    open(path, 'w').write(text)


edit('docs/DESIGN.md', [
    ('''- **Left for later**: placing by dragging, the main display, the workspaces of each display, the arrangement changing by itself when a display is plugged in during a session, the per-game profile, the GPU page and the lights.''',
     '''- **The GPU page** of the panel shows what the card says of itself, read from the kernel's files every two seconds while the page is in view: temperature, use, memory, fan and power. The fan curve and the power limit are LACT's, a program for exactly that, which the page opens, or installs with `kav` when it is not there; it is among the Games of the installer's Software page.
- **Left for later**: placing by dragging, the main display, the workspaces of each display, the arrangement changing by itself when a display is plugged in during a session, the per-game profile, the card's sensors on the bar and the lights.'''),
    ('''- **`Super+T`** opens it. Nineteen pages of the twenty-six are built:''', '''- **`Super+T`** opens it. Twenty pages of the twenty-six are built:'''),
    ('''Wallpaper and Displays are whole pages now: the library with its pictures, and each display's mode, scale, rotation and place. The other seven are listed and say what they wait for.''',
     '''Wallpaper and Displays are whole pages now: the library with its pictures, and each display's mode, scale, rotation and place. **GPU** shows the card's sensors. The other six are listed and say what they wait for: the terminal's shell, the browser, the projects, the agent, its skills, and privacy.'''),
    ('''- **Left for later**: the other seven pages, searching inside the pages,''', '''- **Left for later**: the other six pages, searching inside the pages,'''),
])
edit('docs/MANUAL-TESTS.md', [
    ('''- [ ] **A USB stick**:''',
     '''- [ ] **GPU page**: it names your RX 6800 and shows its temperature, use, memory, fan and power, moving as you look. Start something heavy and watch them rise. "Install LACT" brings the program for the fan curve; try setting a curve there. *The readings were tried on this PC's card from CachyOS; the page itself only in the virtual machine, which has no card.*
- [ ] **A USB stick**:'''),
    ('''- The settings panel has nineteen pages of twenty-six; the rest say what they wait for.''',
     '''- The settings panel has twenty pages of twenty-six; the rest say what they wait for.'''),
    ('''- Neovim's marketplace, the per-application firewall and the GPU page.''', '''- Neovim's marketplace, the per-application firewall, the lights, and a profile for each game.'''),
])
edit('README.md', [
    ('''The settings panel has nineteen of its pages, on `Super+T`:''', '''The settings panel has twenty of its pages, on `Super+T`:'''),
])
print('written')
