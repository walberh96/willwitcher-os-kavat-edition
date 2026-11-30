#!/usr/bin/env python3
"""The design, the mockup and the manual tests: the Software step, the keyring, the SSH
agent, the microphone's noise removal and Arch's news, built on 15 November 2026."""


def edit(path, pairs):
    text = open(path).read()
    for old, new in pairs:
        assert old in text, (path, old[:70])
        text = text.replace(old, new, 1)
    open(path, 'w').write(text)


edit('docs/mockup/index.html', [
    ('''        <div class="step soft"><i>6</i>Software</div>
        <div class="step on"><i>6</i>Appearance</div>
        <div class="step"><i>7</i>Summary</div>
        <div class="step"><i>8</i>Install</div>
        <div class="step"><i>9</i>Finish</div>''',
     '''        <div class="step done"><i>✓</i>Software</div>
        <div class="step on"><i>7</i>Appearance</div>
        <div class="step"><i>8</i>Summary</div>
        <div class="step"><i>9</i>Install</div>
        <div class="step"><i>10</i>Finish</div>'''),
    ("{const sw=S.istep==='software',cur=5;$$('#cal .step').filter(e=>sw||!e.classList.contains('soft')).forEach((e,i)=>{e.className='step'+(e.classList.contains('soft')?' soft':'')+(i<cur?' done':i===cur?' on':'');e.firstElementChild.textContent=i<cur?'✓':i+1;});",
     "{const sw=S.istep==='software',cur=sw?5:6;$$('#cal .step').forEach((e,i)=>{e.className='step'+(i<cur?' done':i===cur?' on':'');e.firstElementChild.textContent=i<cur?'✓':i+1;});"),
    (".step.soft{display:none}.screen[data-istep=software] #cal .step.soft{display:flex}\n", ""),
])

edit('docs/DESIGN.md', [
    ('does the installation in nine steps', 'does the installation in ten steps'),
    ('''6. **Appearance**: theme, light or dark mode and accent hue, with a live preview.
7. **Summary**: exact list of what is going to be done.
8. **Install**: a progress bar, with pictures of the system going by.
9. **Finish**: restart, or stay in the live session.

They are Calamares' own steps, one page for each of its modules: you decided on 15 November 2026 (D43) to keep them, instead of joining them into the seven this list had. The graphics driver is detected without asking, so there is no Hardware step. One more step comes later, between Users and Appearance:

- **Software**: programs that are added to the base system, checked one by one by category, and whether the agent is installed with its model. It needs network; the details are below.
''', '''6. **Software**: programs that are added to the base system, checked one by one by category. It needs network; the details are below.
7. **Appearance**: theme, light or dark mode and accent hue, with a live preview.
8. **Summary**: exact list of what is going to be done.
9. **Install**: a progress bar, with pictures of the system going by.
10. **Finish**: restart, or stay in the live session.

They are Calamares' own steps, one page for each of its modules, and the two pages of the installer's own: you decided on 15 November 2026 (D43) to keep them, instead of joining them into the seven this list had. The graphics driver is detected without asking, so there is no Hardware step.
'''),
    ('''- **Left for later**: the Software step, the answer file, the top bar that says whether there is a network, and "Auto" and "From wallpaper" on the Appearance page.''',
     '''- **Software** is a page of the installer's own too, `software.qml`: the categories, a box for each program, and a line for any other package by its name. The `kavat-software` step installs what was checked with pacman, working on the new system as `pacstrap` does, from the repositories that system is set to. It never stops the installation: with no network, or with a name pacman does not know, the system is installed as it comes, and what was left out is written in `/etc/kavat/kavat-install.toml`, with what was asked for, for `kav install` later. Every program offered is in Arch's own repositories.
- **Left for later**: on the Software page, the programs that are only in the AUR, which wait for their entry in the reviewed list, the agent with its model, and what `pnpm` installs at the first boot; reading `kavat-install.toml` back to repeat an installation; the top bar that says whether there is a network; and "Auto" and "From wallpaper" on the Appearance page.'''),
    ('''- **Left for later**: optional encrypted DNS, the sandbox profiles and Flatpak, the check after updating, the keyring, the indicators of microphone, camera and screen, and the per-application firewall.''',
     '''- **The keyring** is gnome-keyring, opened by the password typed at the login: the login's PAM file gets its two lines when `kavat-greeter` is installed. **SSH keys** are held by an agent of the session, `ssh-agent`, which every app of the session is pointed at; a key is handed to it the first time its password is typed.
- **After `kav update`** the system is looked over with `kav doctor`, and when something is not as it should be it says that `kav undo` goes back to before the update.
- **Left for later**: optional encrypted DNS, the sandbox profiles and Flatpak, the automatic test of the graphical boot after updating, the indicators of microphone, camera and screen, and the per-application firewall.'''),
    ('''- **Left for later**: placing by dragging, the main display, the workspaces of each display, the arrangement changing by itself when a display is plugged in during a session, the per-game profile, the GPU page, the lights and the microphone's noise suppression.''',
     '''- **The microphone's noise suppression** is a file of PipeWire's, in `packages/kavat-base/`: it adds a microphone, "Microphone, noise removed", that listens to the real one through RNNoise and is offered first. It is on for every new user, and the Sound page of the panel turns it off and on.
- **Left for later**: placing by dragging, the main display, the workspaces of each display, the arrangement changing by itself when a display is plugged in during a session, the per-game profile, the GPU page and the lights.'''),
    ('''- **Left for later in this phase**: the rest of the Settings tab, Arch's news, the filters of Browse,''',
     '''- **Arch's news** is read before an update: `kav update` names the items that came out since the last time, and when one asks for something to be done by hand it waits until `kav news` has shown them. Without a network the update goes ahead and says so.
- **Left for later in this phase**: the rest of the Settings tab, the filters of Browse,'''),
    ('''comparing and deleting snapshots, the mouse, the signing of the list, an AUR package depending on another AUR package, the Arch news with its guided interventions, the migrations,''',
     '''comparing and deleting snapshots, the mouse, the signing of the list, an AUR package depending on another AUR package, guiding the interventions the news asks for, the migrations,'''),
])

edit('docs/MANUAL-TESTS.md', [
    ('''- [ ] **While it installs**, pictures of the system go by, each with its line.''',
     '''- [ ] **Software.** With the network cable in, or Wi-Fi joined from the bar before opening the installer: check a few programs in two categories, and type `htop` in "Any other package". After installing, they are there (`pacman -Q firefox htop`), and `/etc/kavat/kavat-install.toml` says what was asked for and what came in. *This was only tried without a network, where it leaves everything out and says so: with a network it has never run. It makes the installation longer by what has to be downloaded.*
- [ ] **While it installs**, pictures of the system go by, each with its line.'''),
    ('''- [ ] **The firewall**:''',
     '''- [ ] **Keys**: `ssh-add -l` in a terminal answers (it says the agent has no keys, not that there is no agent). After the first `git push` over SSH that asks for the key's password, the next one does not ask. `secret-tool store --label test a b`, then `secret-tool lookup a b`, gives it back without asking for a password: the keyring opened with your login.
- [ ] **The microphone**: in the sound controls there is "Microphone, noise removed". Record yourself with it while typing on the keyboard (any recorder, or a call): the keys should be gone. *Never heard: the test machine has no microphone.* Turn it off on the Sound page if it gets in the way.
- [ ] **`kav news`** shows Arch's news since the installation, once there is some.
- [ ] **The firewall**:'''),
    ('''- The installer's Software step, Neovim's marketplace, the per-application firewall, the keyring and the GPU page.''',
     '''- Neovim's marketplace, the per-application firewall and the GPU page.
- In the installer: the programs that are only in the AUR, and repeating an installation from its answer file.'''),
])
print('written')
