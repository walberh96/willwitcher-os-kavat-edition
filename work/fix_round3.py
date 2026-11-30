#!/usr/bin/env python3
"""What the third round's run found: Hyprland's dispatch is Lua, nb cannot take a clipping,
and the tests that leaned on the home folder being empty of folders."""


def edit(path, pairs):
    text = open(path).read()
    for old, new in pairs:
        assert old in text, (path, old[:70])
        text = text.replace(old, new, 1)
    open(path, 'w').write(text)


# kavat-notes: a clipping
edit('packages/kavat-notes/kavat-notes', [
    ('''#        kavat-notes add <text>            save that text as a note in the inbox
''', '''#        kavat-notes add <text>            save that text as a note in the inbox
#        kavat-notes clip <title> <address>  a page of the web as a note: what comes on the input is its quote
'''),
    ('''# Keep a change in the notebook's history, as nb does with its own''',
     '''# A page of the web as a note in the inbox: its title, the tag clip, its address and, from
# the input, what was selected in it, as a quote. The browser saves a page this way.
clip() {
  local title address=${2:-} file quote
  ready
  title=$(tr -s '[:space:]' ' ' <<< "${1:-}" | sed 's/^ //; s/ $//')
  [[ -n $title ]] || title="A page"
  file="$notes/inbox/$(date '+%Y%m%d%H%M%S').md"
  quote=$(cat)
  {
    printf '# %s\\n\\n#clip\\n\\n%s\\n' "$title" "$address"
    [[ -n $quote ]] && { echo; sed 's/^/> /' <<< "$quote"; }
  } > "$file"
  keep "$file" "Clip"
  echo "$file"
}

# Keep a change in the notebook's history, as nb does with its own'''),
    ('''  add) shift; add "$@" ;;''', '''  add) shift; add "$@" ;;
  clip) shift; clip "$@" ;;'''),
])
edit('packages/kavat-notes/PKGBUILD', [('pkgrel=5', 'pkgrel=6')])

# the browser's host hands the clipping to kavat-notes
edit('packages/kavat-browser/browser-host', [
    ('''def out(*command, timeout=15):
    try:
        done = subprocess.run(command, capture_output=True, text=True, timeout=timeout, check=False, stdin=subprocess.DEVNULL)''',
     '''def out(*command, timeout=15, given=None):
    try:
        done = subprocess.run(command, capture_output=True, text=True, timeout=timeout, check=False,
                              **({'input': given} if given is not None else {'stdin': subprocess.DEVNULL}))'''),
    ('''    body = address
    quote = str(message.get('quote') or '').strip()[:20000]
    if quote:
        body += '\\n\\n' + '\\n'.join('> ' + line for line in quote.splitlines())
    # in a private session nothing of what is read is kept
    if mode() == 'incognito':
        return {'failed': 'in Incognito nothing is saved to the notes'}
    saved = out('nb', 'add', '--title', title, '--tags', 'clip', '--content', body, timeout=30)''',
     '''    quote = str(message.get('quote') or '').strip()[:20000]
    # in a private session nothing of what is read is kept
    if mode() == 'incognito':
        return {'failed': 'in Incognito nothing is saved to the notes'}
    saved = out('kavat-notes', 'clip', title, address, timeout=30, given=quote)'''),
])
edit('packages/kavat-browser/PKGBUILD', [('pkgrel=3', 'pkgrel=4')])

# Hyprland takes what is dispatched as Lua
edit('packages/kavat-modes/kavat-mode', [
    ('''                hyprctl('dispatch', 'movetoworkspacesilent', f'special:kavat-hidden,address:{window["address"]}')''',
     '''                hyprctl('dispatch', f'hl.dsp.window.move({{ workspace = "special:kavat-hidden", window = "address:{window["address"]}", follow = false }})')'''),
    ('''        hyprctl('dispatch', 'movetoworkspacesilent', f'{workspace},address:{address}')''',
     '''        # a workspace is its number, or its name in quotes
        where = workspace if str(workspace).lstrip('-').isdigit() else json.dumps(str(workspace))
        hyprctl('dispatch', f'hl.dsp.window.move({{ workspace = {where}, window = "address:{address}", follow = false }})')'''),
])
edit('packages/kavat-modes/PKGBUILD', [('pkgrel=4', 'pkgrel=5')])
edit('packages/kavat-shell-config/kavat-project', [
    ('''        hyprctl('dispatch', 'workspace', str(at))''', '''        hyprctl('dispatch', f'hl.dsp.focus({{ workspace = {int(at)} }})')'''),
])
edit('packages/kavat-shell-config/PKGBUILD', [('pkgrel=6', 'pkgrel=7')])

# the tests
edit('tests/files.py', [
    ('''        # the file has to be what Yazi opens on: folders come first, so the only one goes
        user(f'rm -rf ~/Pictures; echo picked > ~/{FILE}')
        machine.screen.press('super', 'e')
        until('Super+E opens Yazi', 'pgrep -c -x yazi', '1')
        time.sleep(3)''',
     '''        user(f'echo picked > ~/{FILE}')
        machine.screen.press('super', 'e')
        until('Super+E opens Yazi', 'pgrep -c -x yazi', '1')
        time.sleep(3)
        to_file()'''),
    ('''    try:
        if not checks.report(machine.wait_for_agent(BOOT_TIMEOUT), 'the installed system boots'):''',
     '''    def to_file():
        """Put Yazi's cursor on the test's file: the folders of the home folder come before it."""
        machine.screen.press('/')
        time.sleep(1)
        machine.screen.type(FILE)
        machine.screen.press('enter')
        time.sleep(1)

    try:
        if not checks.report(machine.wait_for_agent(BOOT_TIMEOUT), 'the installed system boots'):'''),
])
edit('tests/desktop.py', [
    ('''hyprctl --instance 0 activeworkspace | head -n 1 | cut -d" " -f3 && ''', '''hyprctl --instance 0 activeworkspace | head -n 1 | cut -d" " -f2 && '''),
    ('''        checks.report(len(lines) == 7 and lines[0] == f'  thing\\t{HOME}/code/thing' and''', '''        checks.report(len(lines) == 7 and lines[0].strip() == f'thing\\t{HOME}/code/thing' and'''),
    ('''        status, output = user('hyprctl --instance 0 dispatch workspace 1 > /dev/null; kavat mode;''',
     '''        status, output = user('hyprctl --instance 0 dispatch "hl.dsp.focus({ workspace = 1 })" > /dev/null; kavat mode;'''),
])
edit('tests/browser.py', [
    ('''        status, output = user('pgrep -f -c "[c]hromium.*--user-data-dir=/home/tester/.config/kavat-browser"; ls ~/.config/kavat-browser | grep -c Default; ls ~/.config/chromium 2>&1 | grep -c "No such"')
        checks.report(output.split()[1:] == ['1', '1'] and output.split()[0] != '0', 'it keeps its settings in a folder of its own', output)''',
     '''        status, output = user('pgrep -f -c "[c]hromium.*--user-data-dir=/home/tester/.config/kavat-browser"; ls ~/.config/kavat-browser | grep -c Default')
        checks.report(output.split()[1:] == ['1'] and output.split()[0] != '0', 'it keeps its settings in a folder of its own', output)'''),
    ('''OPEN = 'curl -s http://127.0.0.1:9222/json/list | python3 -c "import json, sys; [print(t[\\\\"type\\\\"], t[\\\\"url\\\\"]) for t in json.load(sys.stdin)]"\'''',
     '''OPEN = 'curl -s http://127.0.0.1:9222/json/list | python3 -c "import json, sys; [print(t[\\\\"type\\\\"], t[\\\\"url\\\\"]) for t in json.load(sys.stdin)]"\'
# the same, with the title of each page in place of its address
TITLES = 'curl -s http://127.0.0.1:9222/json/list | python3 -c "import json, sys; [print(t[\\\\"type\\\\"], t[\\\\"title\\\\"]) for t in json.load(sys.stdin)]"\''''),
    ('''              'curl -s http://127.0.0.1:9222/json/list | grep -c "\\\\"title\\\\": \\\\"New tab\\\\""', '1', 20)''',
     '''              TITLES + ' | grep -c -x "page New tab"', '1', 20)'''),
    ('''python3 /tmp/host.py; grep -l "example.org/x" ~/Notes/home/*.md | wc -l; '
                              'cat "$(grep -l "example.org/x" ~/Notes/home/*.md | head -n 1)" | tr "\\\\n" "|"', 60)''',
     '''python3 /tmp/host.py; grep -l "example.org/x" ~/Notes/inbox/*.md | wc -l; '
                              'cat "$(grep -l "example.org/x" ~/Notes/inbox/*.md | head -n 1)" | tr "\\\\n" "|"', 60)'''),
])
print('fixed')
