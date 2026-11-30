"""Draws Kavat finding a file in the mockup: a second conversation in its panel."""


def edit(path, pairs):
    text = open(path).read()
    for old, new in pairs:
        assert text.count(old) == 1, (path, text.count(old), old[:70])
        text = text.replace(old, new)
    open(path, 'w').write(text)


row = lambda path, when: (f'<div class="afile"><span>{path}</span><span class="sp"></span><span class="muted">{when}</span></div>')
talk = ('      <div class="ag-body js-agfind">\n'
        '        <div class="msg me">find the hosting invoice from March</div>\n'
        '        <div class="tool">⚙ files.find("invoice hosting", in="~", around="2026-03") <span class="badge info">read</span></div>\n'
        '        <div class="msg ai">Two files in your home folder match. The first is the March one.\n'
        '          <div class="afiles">'
        + row('<b>Documents/Invoices/2026-03 invoice hosting.pdf</b>', '11 Mar · 84 KB')
        + row('Documents/Invoices/2026-02 invoice hosting.pdf', '10 Feb · 83 KB')
        + '</div>\n'
        '          <div class="btns"><span class="btn pri">Open the first</span><span class="btn" data-act="files">Show in Yazi</span>'
        '<span class="btn" data-act="find">See all in the search</span></div></div>\n'
        '        <div class="msg me">open it, and tell me the total</div>\n'
        '        <div class="tool">⚙ files.open("~/Documents/Invoices/2026-03 invoice hosting.pdf") <span class="badge ok">reversible</span></div>\n'
        '        <div class="tool">⚙ files.read("…/2026-03 invoice hosting.pdf") <span class="badge info">read</span></div>\n'
        '        <div class="msg ai">Opened in zathura. The total is <b>14.00 EUR</b>: 12.00 for the server and 2.00 for backups.</div>\n'
        '        <div class="msg me">where is grub’s config</div>\n'
        '        <div class="tool">⚙ files.find("grub.cfg", in="/") <span class="badge info">read</span></div>\n'
        '        <div class="msg ai"><b>/boot/grub/grub.cfg</b>, which is the one on the EFI partition. It is written by <b>grub-mkconfig</b>, so a change there is lost; the settings are in <b>/etc/default/grub</b>.</div>\n'
        '      </div>\n')

edit('docs/mockup/index.html', [
    ('      <div class="ag-body">\n        <div class="msg me">dark mode and dim the screen', talk + '      <div class="ag-body js-agmain">\n        <div class="msg me">dark mode and dim the screen'),
    ('<button class="skill" data-act="files"><b>Open files</b><small>Super+E</small></button>',
     '<button class="skill" data-act="files"><b>Open files</b><small>Super+E</small></button><button class="skill" data-act="afind"><b>Find a file</b><small>“find the invoice…”</small></button>'),
    ('.tool{display:flex;align-items:center;gap:.6em;',
     '.js-agfind{display:none}.screen[data-afind=true] .js-agfind{display:flex}.screen[data-afind=true] .js-agmain{display:none}\n'
     '.afiles{display:flex;flex-direction:column;gap:.25em;margin:.6em 0 .2em;font-family:var(--mono);font-size:.84em}\n'
     '.afile{display:flex;gap:1em;padding:.3em .6em;border-radius:calc(var(--r)*.5);background:var(--surface);border:.1em solid var(--border)}\n'
     '.tool{display:flex;align-items:center;gap:.6em;'),
    ("ktab:'dash',fnd:'home',", "ktab:'dash',fnd:'home',afind:false,"),
    ("  screen_.dataset.ov=ov;\n", "  screen_.dataset.ov=ov;screen_.dataset.afind=S.afind;\n"),
    ("    else if(a==='grub')S.scene='grub';", "    else if(a==='afind'){S.scene='agent';S.afind=true}\n    else if(a==='find')S.scene='find';\n    else if(a==='grub')S.scene='grub';"),
    ("{S.scene=t.dataset.scene;S.pick=false;", "{S.scene=t.dataset.scene;S.afind=false;S.pick=false;"),
])
edit('tools/screenshots.sh', [('  "agent|scene=agent"\n', '  "agent|scene=agent"\n  "agent-find|scene=agent&afind=true"\n')])
edit('docs/DESIGN.md', [
    ("In phase 4 Kavat gets a `find_files` tool that asks the same engine, so a file can be asked for by voice.",
     "In phase 4 Kavat gets a `files.find` tool that asks the same engine, so a file can be asked for by typing or by voice: it answers with the files it found and offers to open one, show it in Yazi or hand the whole list to the search. Finding is a read; opening a file is a reversible action, like the rest of its tools."),
])
print('done')
