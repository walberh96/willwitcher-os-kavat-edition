#!/usr/bin/env python3
"""Move D41, D42 and D43, approved on 15 November 2026, into the design, the mockup and the README."""
import re


def edit(path, pairs):
    text = open(path).read()
    for old, new in pairs:
        assert old in text, (path, old[:70])
        text = text.replace(old, new, 1)
    open(path, 'w').write(text)


# the mockup: nine steps, and Software as the step that comes later
edit('docs/mockup/index.html', [
    ('''        <div class="step done"><i>✓</i>Welcome</div>
        <div class="step done"><i>✓</i>Disk</div>
        <div class="step done"><i>✓</i>User</div>
        <div class="step done"><i>✓</i>Hardware</div>
        <div class="step done"><i>✓</i>Software</div>
        <div class="step on"><i>6</i>Appearance</div>
        <div class="step"><i>7</i>Install</div>''',
     '''        <div class="step done"><i>✓</i>Welcome</div>
        <div class="step done"><i>✓</i>Location</div>
        <div class="step done"><i>✓</i>Keyboard</div>
        <div class="step done"><i>✓</i>Partitions</div>
        <div class="step done"><i>✓</i>Users</div>
        <div class="step soft"><i>6</i>Software</div>
        <div class="step on"><i>6</i>Appearance</div>
        <div class="step"><i>7</i>Summary</div>
        <div class="step"><i>8</i>Install</div>
        <div class="step"><i>9</i>Finish</div>'''),
    ("{const sw=S.istep==='software',cur=sw?4:5;$$('#cal .step').forEach((e,i)=>{e.className='step'+(i<cur?' done':i===cur?' on':'');e.firstElementChild.textContent=i<cur?'✓':i+1;});",
     "{const sw=S.istep==='software',cur=5;$$('#cal .step').filter(e=>sw||!e.classList.contains('soft')).forEach((e,i)=>{e.className='step'+(e.classList.contains('soft')?' soft':'')+(i<cur?' done':i===cur?' on':'');e.firstElementChild.textContent=i<cur?'✓':i+1;});"),
    (".step.on{background:var(--surface)",
     ".step.soft{display:none}.screen[data-istep=software] #cal .step.soft{display:flex}\n.step.on{background:var(--surface)"),
])

# the design document
path = 'docs/DESIGN.md'
text = open(path).read()
start = text.index('1. **Welcome**: language, keyboard and requirements check')
end = text.index('**How it is built.** In `installer/`')
text = text[:start] + '''1. **Welcome**: language and requirements check (UEFI, RAM, disk).
2. **Location**: region and time zone.
3. **Keyboard**: `us` or `es`, with a place to try it.
4. **Partitions**: erase everything, alongside another system, or manual. Btrfs and subvolumes already decided; encryption as a switch, off by default.
5. **Users**: name, password, host name.
6. **Appearance**: theme, light or dark mode and accent hue, with a live preview.
7. **Summary**: exact list of what is going to be done.
8. **Install**: a progress bar, with pictures of the system going by.
9. **Finish**: restart, or stay in the live session.

They are Calamares' own steps, one page for each of its modules: you decided on 15 November 2026 (D43) to keep them, instead of joining them into the seven this list had. The graphics driver is detected without asking, so there is no Hardware step. One more step comes later, between Users and Appearance:

- **Software**: programs that are added to the base system, checked one by one by category, and whether the agent is installed with its model. It needs network; the details are below.

''' + text[end:]
for old, new in [
    ('does the installation in 7 screens', 'does the installation in nine steps'),
    ("- **The steps are Calamares' own nine**, not the seven of the list above: Welcome, Location, Keyboard, Partitions, Users, Appearance, Summary, Install and Finish. Hardware and Software are not built.\n", ''),
    ('- **Left for later**: the Hardware and Software steps, the answer file,', '- **Left for later**: the Software step, the answer file,'),
    ('what was chosen on screen 6 is applied', 'what was chosen on the Appearance step is applied'),
    ('Two terminal tools become pieces of the system, each with its fork: the one that shows what machine this is and the one that shows what is running.',
     'Two terminal tools become pieces of the system: the one that shows what machine this is and the one that shows what is running. You decided on 15 November 2026 (D42) that the first needs no fork, and that the second is forked in phase 4, when there is an agent for it to ask.'),
    ('**System information (`kavat-fetch`).** It is a fork of fastfetch. It starts from fastfetch',
     '**System information (`kavat-fetch`).** It is fastfetch as Arch packages it, with a settings file the theme writes: everything below is done from that file, where a line can be what a command prints. It starts from fastfetch'),
    ('They are new modules, and that is what justifies the fork.', 'They are lines that run a command.'),
    ('**System monitor (`kavat-top`).** It is a fork of btop, which you already used in Endgame.',
     "**System monitor (`kavat-top`).** It is a fork of btop, which you already used in Endgame; until phase 4 it is btop itself, in the theme's colours."),
    ('The two forks follow the rule of the others: they are small and carry their `PATCHES.md`.',
     'The fork of btop follows the rule of the others: it is small and carries its `PATCHES.md`.'),
    ('This is the first part, and it is not forks yet:', 'This is the first part:'),
    ('- **Left for later**: the forks themselves and all they are for: the cat as an image, the agent and health lines, asking Kavat about a process,',
     '- **Left for later**: in `kavat-fetch`, the cat as an image and the agent and health lines; and the fork of btop with all it is for: asking Kavat about a process,'),
]:
    assert old in text, old[:60]
    text = text.replace(old, new, 1)
found = re.search(r'- \*\*It asks the network for nothing by itself\*\* \(D40, 14 November 2026\)\.[^\n]*', text)
text = (text[:found.end()] + ' The cover of what is playing and the picture of a notification are not fetched either when they are an address on the network: you decided on 15 November 2026 (D41) to leave it so.' + text[found.end():])
open(path, 'w').write(text)

edit('README.md', [
    ('`kavat fetch` is a fork of fastfetch: the Kavat cat', "`kavat-fetch` is fastfetch with the system's own settings: the Kavat cat"),
])

path = 'docs/PENDING.md'
text = open(path).read()
start, end = text.index('## Summary'), text.index('Settled on 14 November 2026:')
text = text[:start] + '''## Summary

There are no pending decisions.

Settled on 15 November 2026:

- **D41**, covers and pictures that come from the network: left as it is, not fetched.
- **D42**, `kavat-fetch` and `kavat-top` without forks: fastfetch stays without a fork for good; btop is forked in phase 4, with the agent.
- **D43**, the installer's steps: Calamares' own nine are kept, and the design and the mockup list them.

''' + text[end:]
open(path, 'w').write(text)
print('settled')
