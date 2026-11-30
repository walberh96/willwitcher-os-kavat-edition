#!/usr/bin/env python3
"""The tests for the third round: projects, the kavat command, the palette, the screen's
text, the lights, the marketplace and the new pages. Run once the suite is not running."""


def edit(path, pairs):
    text = open(path).read()
    for old, new in pairs:
        assert old in text, (path, old[:70])
        text = text.replace(old, new, 1)
    open(path, 'w').write(text)


edit('tests/desktop.py', [
    ('''        for page in ('wallpaper', 'displays'):''',
     '''        print('projects, the one command and the palette', flush=True)
        status, output = user('mkdir -p ~/code/thing && cd ~/code/thing && kavat project new thing > /dev/null && kavat-project | cut -f1,2 && '
                              'kavat project open thing && sleep 4 && hyprctl --instance 0 activeworkspace | head -n 1 | cut -d" " -f3 && '
                              'hyprctl --instance 0 clients | grep -c "class: kitty$"; kavat project open thing; kavat-project | cut -c1; kavat nothing 2>&1 | head -n 1')
        lines = output.split('\\n')
        checks.report(len(lines) == 7 and lines[0] == f'  thing\\t{HOME}/code/thing' and lines[1].startswith('thing: workspace ') and lines[2] == lines[1].split()[-1]
                      and lines[3] == '2' and lines[4] == lines[1] and lines[5] == '*' and 'there is no nothing' in lines[6],
                      'a project opens its terminal and its editor on a workspace of its own, and opening it again only goes there', output)
        status, output = user('hyprctl --instance 0 dispatch workspace 1 > /dev/null; kavat mode; kavat theme get mode; kavat-shell msg plugins list | grep -c "kavat/palette.*enabled"; '
                              'kavat-shell msg config-get bar.default.end | grep -c -E "privacy|keyboard-layout"; tesseract --list-langs 2> /dev/null | grep -c -x -E "eng|spa"; '
                              'cat ~/.local/state/kavat/theme/current/lights/colour; grep -c "screen-text" /usr/share/kavat/hypr/hyprland.lua')
        checks.report(output.split() == ['coder', 'dark', '1', '2', '2', 'f2a93b', '1'],
                      "kavat is one command for the system's own, the launcher has the system's things, the bar marks who listens and which keyboard, "
                      "the screen's text can be read in two languages, and the lights have their colour", output)

        for page in ('wallpaper', 'displays', 'projects', 'privacy', 'gpu'):'''),
])
edit('tests/editor.py', [
    ('PLUGINS = 15  # as editor/PKGBUILD lists them', 'PLUGINS = 17  # as editor/PKGBUILD lists them'),
])
edit('work/rest.sh', [
    ('settings modes desktop backup snapshots safemode; do run $t; done', 'settings modes desktop backup browser snapshots safemode; do run $t; done'),
    ('settings modes desktop backup snapshots safemode; do run $t --encrypted; done', 'settings modes desktop backup browser snapshots safemode; do run $t --encrypted; done'),
])
print('tests written')
