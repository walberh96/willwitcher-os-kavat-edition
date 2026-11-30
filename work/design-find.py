"""Moves the approved file search (D36) from the pending list into the design."""


def edit(path, pairs):
    text = open(path).read()
    for old, new in pairs:
        assert text.count(old) == 1, (path, text.count(old), old[:70])
        text = text.replace(old, new)
    open(path, 'w').write(text)


SECTION = '''## File search

One search for the whole system, instant, with the same picker wherever it is opened. Decided on 14 November 2026 (D36). It is not built yet; the mockup shows it under "File search".

**One engine.**

| What is searched | With | Why |
| --- | --- | --- |
| Your files, by name | `fd`, live | On an NVMe disk it lists hundreds of thousands of files in a fraction of a second and is never out of date, so your own files need no index |
| The whole disk, by name | `plocate`, an index | It answers in milliseconds. The installer builds the index as its last step, so the first search is already instant; after that it is rebuilt once a day and after every `kav` transaction |
| Text inside files | `ripgrep`, live | Fast enough for a home folder, and always correct |

What files say is not indexed, only their names.

**One picker.** `fzf` everywhere, so the keys and the look are the same in the four places below. It is already in the system, and both zsh and Neovim support it first-class.

**Four doors.**

- **The terminal.** `kavat-find` opens the search full screen: type to filter, a preview of the file on the right, `Enter` opens it, `Ctrl+O` opens its folder in Yazi and `Ctrl+Y` copies its path. `Ctrl+F` goes round the three sources: your files, the whole disk and text inside files. A result of a text search opens in Neovim at that line.
- **zsh.** `Tab` shows the completions in the same picker instead of zsh's own menu, with a preview: files, folders, options, processes. This is the `fzf-tab` plugin, packaged in `[kavat]` if Arch's repositories do not have it. `Ctrl+R` searches the history, `Ctrl+T` pastes a file's path into the command, `Alt+C` jumps to a folder and `Ctrl+G` searches text inside files.
- **Neovim.** `fzf-lua` is the one picker: files, text, buffers, recent files, help. It takes the place of Telescope, which did the same more slowly. `<leader>ff`, `fg`, `fb` and `fr` stay as they are.
- **The desktop and Kavat.** `Super+Shift+F` opens the search as a floating window from anywhere, and the palette gets a files mode. In phase 4 Kavat gets a `find_files` tool that asks the same engine, so a file can be asked for by voice.

'''

edit('docs/DESIGN.md', [
    ('Updated on 13 November 2026 ·', 'Updated on 14 November 2026 ·'),
    ('## Notes\n', SECTION + '## Notes\n'),
    ('| Notes | `Super+Shift+N` | New |\n', '| Notes | `Super+Shift+N` | New |\n| File search | `Super+Shift+F` | New |\n'),
    ('neo-tree, telescope, fzf-lua, render-markdown,', 'neo-tree, fzf-lua, render-markdown,'),
])
edit('CLAUDE.md', [('(D1 to D34 are used; the next is D35)', '(D1 to D36 are used; the next is D37)')])

open('docs/PENDING.md', 'w').write('''# Willwitcher-OS Kavat Edition — Pending decisions

Updated on 14 November 2026 · [Design document](DESIGN.md) · [Interactive mockup](mockup/index.html)

## How it works

Only what waits for your decision is here. Everything else lives in the [design document](DESIGN.md) and in the mockup.

- **If you approve something**, it goes to the design document and to the mockup, and leaves this file.
- **If you reject it**, it is deleted from here and is not asked again.
- **To answer**, the number in the chat is enough ("D1 yes, D5 no"), or write the answer next to the decision in this file.

## Summary

There are no pending decisions.

The last two were settled on 14 November 2026:

- **D35**, a minimum time for the loading screen: rejected. It is not needed for now.
- **D36**, one file search for the whole system: approved, and now in the design document under "File search".
''')
print('done')
