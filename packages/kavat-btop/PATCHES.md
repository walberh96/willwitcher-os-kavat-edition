# The patches of kavat-btop

btop is built from its release, the one Arch's repositories have on the day of
`iso/arch-snapshot`, with these patches. Each is small and made against that release; a new
version of btop means making them again against it.

| Patch | What it does | Why it is not a setting |
| --- | --- | --- |
| `ask-kavat.patch` | `K` on a process, in the processes box, starts `/usr/lib/kavat/top-ask` with the process' number, which asks Kavat about it; with vim's keys on, `K` kills as it did and `A` asks. A line of the help says so. | btop runs no program of the person's on a key. |

| `system-mode.patch` | The system's mode, Coder, Gamer or Incognito, is on the title of the first box, after the container engine's name when there is one. It is read from `~/.local/state/kavat/mode.json`, which `kavat-mode` keeps, at each update, and the title is drawn again when it changes. Where that file is not, nothing is drawn. | btop's title has no place for a text of the person's. |
| `part-of.patch` | A column of the processes box, Part of, where the box is at least 96 columns wide: browser, containers, Kavat, games, desktop, apps, terminal, system, kernel, or the project whose folder the process works in, from the files `kavat-project` keeps. A process says it by its own name, its service or its folder; one with nothing of its own is part of what started it, and what the desktop opens is an app. It is worked out once for a process. The filter finds it too: `f` and `kavat` leaves Kavat's processes. | btop knows a process' user and its parent, not what it belongs to. |

A patch is made against the release with the patches before it applied, in the order of
this table.

Not built yet, from the design: the processes gathered under what they are part of, which
the column only names, the agent in the graphics card's box, the services, the history of a day as a tab, which
`kavat-top --history` draws outside btop for now, and the jump from a process to its rules.
