# Willwitcher-OS Kavat Edition — Progress

Updated on 28 November 2026, 16:10 · [Design document](DESIGN.md) · [Pending decisions](PENDING.md) · [Manual tests](MANUAL-TESTS.md) · [Phase 4 plan](../agent/PLAN.md)

This page is kept for reading on a phone: where the work stands, what was decided without you and waits for your look, and what is next. It is brought up to date and pushed after each step.

## Now

**Working on:** the first full run of the tests on the new ISO found one real fault and four of the tests' own (see the log). They are fixed; the agent's packages are building again with memory, alerts and the terminal's help in them, then the ISO and the whole of the tests once more.

**Next, in order:**

1. ~~A USB stick in NTFS mounts by itself~~ — done, see P2.
2. ~~The model's test, on the processor, and the model chosen~~ — Qwen3 4B Instruct, see R20.
3. ~~Ollama and the model inside the system~~ — written, in the next ISO.
4. ~~The voice built and tried~~ — built; it speaks and understands in the virtual machine. To be heard on the PC.
5. Every package built, the ISO, the whole of the tests, the new ISO on the stick. *Built once; being run again after the fixes.*
6. ~~Memory, alerts, help in the terminal, the rest of the Agent & voice page~~ — written, in this build. Then the wake word and the rest.

## Problems that need your eyes

| | What | Where it stands |
| --- | --- | --- |
| P1 | **The build PC goes down when the model runs on the graphics card.** Twice on 19 November, each time some ten minutes into the model's test with Ollama on Vulkan (Radeon RX 6800): the machine stops dead, nothing in the log, 82 °C at the card's hottest point, far from its limit. | Nothing runs on the card while I work alone, since a stop leaves the PC off until you turn it on. The test runs on the processor instead. This has to be looked at with you present: it is the same card Kavat's model will use. |
| P2 | **A stick in NTFS did not mount**, as you found. | **Fixed, in the next ISO.** Found: a stick pulled out of Windows without ejecting is marked "dirty", and the kernel's NTFS driver refuses it unless told to go ahead; you only saw "error mounting". Reproduced in the virtual machine with that exact message, and now it mounts and can be written. The system also brings the tools to format and check NTFS and exFAT, which it lacked. `tests/desktop.py` tries it from now on. |

## Decisions I took, for your review

Each is built on. Say no to one and it is redone.

| | Decision | Why |
| --- | --- | --- |
| R1 | The talk key is **`Super+A`, held**. | The design named no key; it was free. |
| R2 | A skill's file is as the mockup draws it: `name`, `steps = ["mode.set gamer"]`, `phrase`, `key`, `needs`, plus `pinned`. | The mockup is the target. |
| R3 | What you pin to Kavat's panel is kept in `~/.config/kavat/skills.toml`, apart from the skills themselves. | So that a skill of the system's can be pinned without copying it. |
| R4 | The question of a call that changes the system is shown where you are: the panel, the terminal, and a notification only when neither is there. | One question, not two at once. |
| R5 | Whisper's model is **small, English**; Supertonic-3 speaks with the voice F2. Both come inside the package. | Nothing is fetched when Kavat is first spoken to. |
| R6 | The tools that read a file never read keys or passwords (`~/.ssh`, `.env`, the browser's folder, the keyrings…), and only read inside your home folder. | What a model reads it may repeat. |
| R7 | git's tools do not reach the network yet (no pull, fetch or push). | The design keeps them off until the network tools are on. |
| R8 | Ollama was installed on the build PC from Arch's archive of packages, not from CachyOS' mirrors, which no longer had that version. | D55, approved. |
| R10 | The model comes **inside the system**, as a package of 3.3 GB, instead of being downloaded the first time. | It works with no network from the first minute; size is not a cost. |
| R11 | **Kavat is on for each new person**, and Ollama from the installation. The Agent & voice page turns it off. | It is the system's main piece; it holds no memory of the card until asked. |
| R12 | **Gamer mode stops Kavat's brain** and takes the model off the card. Skills still work. | The card is the game's. |
| R13 | NTFS disks are mounted by the kernel's driver told to go ahead with a volume marked dirty, not by the older ntfs-3g. | It is faster, and Windows checks the disk itself next time. |
| R14 | The island's cat is a glyph and its whiskers are bars that move, not the mockup's drawn head and wavy lines. | What a plugin of the shell can draw today; the mockup stays the target. |
| R15 | Kavat's **memory is a notebook of your notes**, `kavat`: what it is told to remember is a note you can read, change and delete like any other. Nothing is kept in Incognito. | No second store to look after, and nothing it knows that you cannot see. |
| R16 | **Alerts** look every ten minutes at what the system's doctor finds, a home disk over 90 %, a backup that failed and a process that has the processor; each is told once a day, as a notification with what mends it, and never in Gamer mode. | The design's alerts, with nothing running all the time. |
| R17 | The terminal's help is **`Ctrl+Shift+X`** in Kitty: Kavat is given what the last command wrote, with no tools, and says what went wrong. | The key was free in Kitty; with no tools it can change nothing. |
| R18 | Kavat's answer arrives whole, not word by word. | OpenJarvis' server does not send an agent's words as they come; changing that is its own piece of work. |
| R19 | Kavat's brain starts **with the desktop**, not at login before it. | Started before, its tools had no Hyprland to speak to: the fault the tests found. |
| R20 | **The model is Qwen3 4B Instruct**, not Qwen3.5 4B, the starting point. | It won the test by sixteen cases of 176, was the only one to always answer a plain question plainly and to say when no tool fits, and is quicker. The design said the test decides. The Agent & voice page still lets you put another. |
| R21 | A skill's key is refused when the desktop already has those keys; the four skills of the system's that name a key (`Super+B`…) only say which shortcut does the same. | One key, one thing. |
| R22 | What launches a skill by itself is written `when = "login"`, `"mode gamer"` or `"08:30"`; an hour is every day. A skill that a mode launches cannot change the mode. | The three triggers the design names, and no loop. |
| R23 | A skill that needs a package that is missing installs it as its first step, asking once for the whole skill. | "Its packages through `kav`", with the same question as any change of the system. |
| R24 | "Save as a skill" names the skill as what you typed, and that is its phrase. | Typed again, it does the same without the model; no window to fill in. |
| R25 | git's fetch, pull and push are tools now, **off** until you turn "Tools that reach the network" on, on the Agent & voice page. A pull only moves a branch forward, a push asks first, and there is no forced push at all. | The design's "off until the network tools are turned on", with the switch it did not name. |
| R26 | In Incognito, what Kavat is asked and does is kept in memory only, and deleted on leaving the mode; it still shows what it did, with its Undo, while the mode lasts. | The design's "active, without saving history". |
| R9 | `tests/kav.py` now accepts `--noconfirm` in what `kav undo` shows. | It is what pacman really wrote down when nobody is at a terminal. |

## Phase 4, the agent

| Part | State |
| --- | --- |
| `kavatd`, the daemon with the typed tools | Built, tested. 79 tools; the last 32 tried by hand in the virtual machine |
| `kavatd-mcp`, the tools as the brain's only ones | Built, tested |
| The brain, OpenJarvis at one commit | Built, tested with a stand-in for the model |
| Kavat's own agent: few tools at a time, calls written as text | Built, tested |
| `kavat ask` | Built, tested |
| The panel, `Super+Space` | Built, tested |
| The question inside the panel | Built, tested |
| Skills: twenty of the system's, yours, buttons, phrases | Built, tested |
| The Skills page of the settings | Built, tried by hand; its automatic test has not run yet |
| The Agent & voice page | Its first half: the switch, the model, what Kavat did with Undo |
| `kav` asking for the password through the desktop | Built, tested |
| The model chosen by the test | **Qwen3 4B Instruct** (R20). Of 176 cases on the processor: Qwen3 4B Instruct 91.5 % (2 wrong calls that would do harm), Qwen3.5 4B 82.4 % (3), LFM3 1.7B 82.4 % (6), Qwen3.5 2B 69.3 % (0), Ministral 3 3B 67.6 % (2). Three more runs of the winner are running to confirm it. Its memory on the card waits for P1 |
| Ollama and the model in the system | Built, in the new ISO: Ollama lists the model with no network |
| The voice | Built. In the virtual machine it speaks a sentence in 3 s and understands it in 2.5 s. **Not heard on a real machine yet** |
| The voice's island under the bar | Built, tried by hand |
| The talk key, `Super+A` held | Built, tried |
| Memory | Built, tried by hand in the virtual machine |
| Alerts | Built, tried by hand |
| Help in the terminal, `Ctrl+Shift+X` | Built, tried by hand |
| A skill's own key, and what launches it by itself | Written, tried by hand; being built |
| A skill's packages, Save as a skill, the AUR alert, key and trigger on the Skills page | Written; not built yet |

## Phase 3, still open

The last pass by hand (section 22 of the manual tests), remote access tried on the PC, the six AUR packages of D44, and Endgame's aliases.

## What is where

- The last ISO whose whole test suite passed: 18 November's packages, built on 19 November, with Kavat Chromium 157.
- Both sticks have that ISO: the old 8 GB one and the new 29 GB Cruzer, written and compared byte by byte on 28 November. It does **not** have the NTFS fix yet: the next ISO will.

## Log

- **28 Nov, 16:10.** Memory, alerts and the terminal's help tried in the virtual machine, two faults of memory fixed. New: a skill's own key and its triggers (login, a mode, an hour).
- **28 Nov, 15:55.** The model's test ended on the processor and chose Qwen3 4B Instruct; the package, the settings, the design and the mockup say so.
- **28 Nov, 15:50.** Everything built and the ISO made; its first run of the tests found: Kavat's daemon started before the desktop and could not reach Hyprland (real, fixed, R19); the tests' own machine closes badly on this PC under load, the disk watcher got in the way of the NTFS check, and two checks of the agent's test read their answer wrongly (the tests', fixed). Memory, alerts and the terminal's help merged in.
- **28 Nov, 14:00.** The voice works in the virtual machine; the island; the talk key; the model's package and Ollama in the installer; the new tools tried, three small faults fixed.
- **28 Nov, 13:45.** NTFS sticks that were not ejected now mount (`packages/kavat-files/mount_options.conf`); NTFS and exFAT tools in the system. The new stick written with the last tested ISO.
- **28 Nov, 13:20.** This page. Everything up to here pushed.
- **19 Nov.** The whole suite passed on Arch's repositories of 18 November with Chromium 157. D52 to D57 approved and written into the design. The question inside the panel, skills, the Skills page, 79 tools, the voice as written. The PC went down twice under the model's test.
