# The patches of kavat-btop

btop is built from its release, the one Arch's repositories have on the day of
`iso/arch-snapshot`, with these patches. Each is small and made against that release; a new
version of btop means making them again against it.

| Patch | What it does | Why it is not a setting |
| --- | --- | --- |
| `ask-kavat.patch` | `K` on a process, in the processes box, starts `/usr/lib/kavat/top-ask` with the process' number, which asks Kavat about it; with vim's keys on, `K` kills as it did and `A` asks. A line of the help says so. | btop runs no program of the person's on a key. |

Not built yet, from the design: the processes grouped by what they are part of, the agent
in the graphics card's box, the system's mode, the services, the history of a day and the
jump from a process to its rules.
