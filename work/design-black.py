p = 'docs/DESIGN.md'
s = open(p).read()
def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:60])
    s = s.replace(old, new)
rep("- **No cut between menu and loading**: the kernel keeps the screen as the menu left it until Plymouth draws. Between the loading screen and the login there is an instant of black, that of the X server starting; how noticeable it is on the RX 6800 is checked on the PC.",
    "- **No cut between menu and loading.** Two things keep the picture on the screen. GRUB shows its console while it starts an entry, and it draws the theme's picture behind it instead of black. And Plymouth draws at once on the screen the firmware left, with `plymouth.use-simpledrm` on the kernel line, instead of waiting for the graphics driver. The first try on the PC, on 13 November 2026, showed why both are needed: the RX 6800's driver takes until second 8.5 to be ready, Plymouth was waiting for it, and what stayed on the screen meanwhile was GRUB's console, a black box. Between the loading screen and the login there is an instant of black, that of the X server starting.")
rep("They already have their theme; in a virtual machine the menu and the loading screen link up without a break, and it still has to be looked at on the PC.",
    "They already have their theme. The first try on the PC showed a black box between the menu and the login; its two causes are fixed and checked in a virtual machine without a graphics driver, and the PC has to be tried again.")
open(p, 'w').write(s)
