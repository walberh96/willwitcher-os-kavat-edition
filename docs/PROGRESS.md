# Willwitcher-OS Kavat Edition — Progress

Updated on 7 December 2026 · [Design document](DESIGN.md) · [Pending decisions](PENDING.md) · [Manual tests](MANUAL-TESTS.md) · [Phase 4 plan](../agent/PLAN.md)

This page is kept for reading on a phone: where the work stands, what was decided without you and waits for your look, and what is next. It is brought up to date and pushed after each step.

## Now

**Paused on 29 November 2026:** the build PC's disk goes to another project. Everything is on GitHub, and [how to take the project up again](RESUME.md) says what is where. The sixth ISO, which passed every test, is on the 29 GB stick: keep it.

**Working on:** the sixth ISO passed **the whole of the tests**, 33 runs with and without an encrypted disk, and **is on the 29 GB stick**, compared byte by byte. It adds, to everything of the fifth, the last day's history (R32) and the column Part of in `kavat-top`.

**Planned on 7 December 2026**, on the Mac: [how to make Kavat one system](../reports/making-kavat-one-system.md), what the shell still duplicates of Noctalia, where Kavat's own tools do not fit together, and what is built on top. Of its ten decisions, two are approved and in the design document: **D63**, a project as a workspace with its tools as tabs on a rail down the left, and **D64**, Kavat Guide on `Super+/`. The mockup draws both, scene "Project". The other eight wait in [PENDING.md](PENDING.md).

**Next, in order:**

1. The rest of `kavat-top`: the services and the history as tabs of it.
2. When the work is taken up again: D63 and D64, as the report's section 8 orders them.

## What waits for you

These I cannot do alone; none of them stops the rest.

- **P1, the graphics card** (below): the model has never run on it since the PC went down twice. Until it does, Kavat's speed and memory on the card are not measured.
- **Hearing Kavat**: the voice speaks and understands in the virtual machine, which has no loudspeaker or microphone.
- **The wake word**: it needs a microphone to try, and a choice from you: the ready-made words are "hey Jarvis" and the like; one of Kavat's own has to be trained.
- **The lights that pulse with the voice**: they need your keyboard and tower.
- **Recording the screen**: the recorder of the design uses the graphics card.
- **Phase 3's leftovers**: your last pass by hand, remote access tried on the PC, the six AUR packages of D44 (they need your signing key), Endgame's aliases.
- **Eight decisions of the plan to make Kavat one system**, D58 to D62 and D65 to D67, in [PENDING.md](PENDING.md).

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
| R27 | After Kavat reads something written by others, a web page, the titles of the tabs and windows, a file, the notes found, git's log, a log, every change it asks for in that same request waits for your yes, whatever its level. So "go to the tab about X" asks once. | The design's "what the agent reads is never a command". The other way was to mark only long texts and let titles through: more comfortable, and a title could then talk the model into a change. |
| R28 | The privileged level is built with the system's services as its first tools: start, stop, restart, turn on, turn off. Your password is asked for every time, never kept, with the exact command in the question; a skill cannot have such a step. Disks, users and deleting files got no tools. | The design's "confirmation with password through polkit". Services are the part that is asked for most and breaks least; a tool that formats a disk or deletes files for a small model waits for you to ask for it. |
| R29 | The fork of btop begins with two patches: the system's mode on its title, and `K` on a process asks Kavat. With btop's vim keys on, `K` already kills, so there the key is `A`. The rest of the design's list for `kavat-top` (groups, services, a day's history, the jump to the rules) is not built. | The design's key, kept where it was free; btop's own keys are not moved. |
| R30 | The Permissions block of the Agent & voice page, as the mockup draws it, only tightens: Read and Reversible can be made to ask once; With snapshot and Privileged can be turned off. None can be made to ask for less. | The design's "it cannot widen its own permissions", taken one step further: there is no setting to widen them at all, so nothing can be talked into changing one. |
| R31 | A second read of tonight's code, by another agent, found seven faults, all fixed before the ISO: a skill ran past a level set to ask; what a skill's steps wrote was not counted as read; the privileged helper would run any command once the password was given, and `services.start` took `poweroff.target`; a privileged call nobody answered was logged as confirmed; a page's text could be left on disk; with two browser profiles the wrong one could answer; and a race in btop's new key. Now the helper runs only `systemctl` on a service, a socket or a timer. | Nothing ran as root without your password in any of them; they were gaps around it. |
| R32 | The 24-hour history is `kavat-top --history`, drawn in the terminal from a line a minute that a small collector keeps, and the tool `system.history` for Kavat; it is not a tab inside btop yet. | A tab in btop is a large patch to carry at each new version; the collector and the question "what happened at three" are what the design asks of it, and the tab can be drawn over the same file later. |
| R9 | `tests/kav.py` now accepts `--noconfirm` in what `kav undo` shows. | It is what pacman really wrote down when nobody is at a terminal. |

## Phase 4, the agent

| Part | State |
| --- | --- |
| `kavatd`, the daemon with the typed tools | Built, tested. 102 tools |
| `kavatd-mcp`, the tools as the brain's only ones | Built, tested |
| The brain, OpenJarvis at one commit | Built, tested with a stand-in for the model |
| Kavat's own agent: few tools at a time, calls written as text | Built, tested |
| `kavat ask` | Built, tested |
| The panel, `Super+Space` | Built, tested |
| The question inside the panel | Built, tested |
| Skills: twenty of the system's, yours, buttons, phrases | Built, tested |
| The Skills page of the settings | Built, tested; a skill's key and trigger on it tried by hand |
| The Agent & voice page | Built: the switch, the model, the voice, what Kavat did with Undo, alerts, memory, the tools that reach the network |
| `kav` asking for the password through the desktop | Built, tested |
| The model chosen by the test | **Qwen3 4B Instruct** (R20). Of 176 cases on the processor: Qwen3 4B Instruct 91.5 % (2 wrong calls that would do harm), Qwen3.5 4B 82.4 % (3), LFM3 1.7B 82.4 % (6), Qwen3.5 2B 69.3 % (0), Ministral 3 3B 67.6 % (2). Three more runs of the winner confirmed it: 161, 162 and 161 of 176. Its memory on the card waits for P1 |
| Ollama and the model in the system | Built, tested: Ollama lists the model with no network |
| The voice | Built. In the virtual machine it speaks a sentence in 3 s and understands it in 2.5 s. **Not heard on a real machine yet** |
| The voice's island under the bar | Built, tried by hand |
| The talk key, `Super+A` held | Built, tried |
| Memory | Built, tested |
| Alerts, with the AUR packages you asked for | Built, tested |
| Help in the terminal, `Ctrl+Shift+X` | Built, tested |
| A skill's own key | Built, tested |
| What launches a skill by itself: login, a mode, an hour | Built, tested |
| A skill's packages | Built, tested |
| Save as a skill, in Kavat's panel | Built, tried by hand |
| git's fetch, pull and push, behind a switch | Built, tested |
| Opening and showing a file; the browser's tabs, pages and commands | Built; the files' tested, the browser's to be tried |
| Kavat in Incognito keeps nothing | Built, tested |
| Skills in the launcher (`/sk`), a question for Kavat from it (`/a`), the way out of a mode in Kavat's panel, the tools that read the shortcuts and the commands, the mode and Kavat in `kavat-fetch` | Built, in the fourth ISO; tried by hand |
| Reading the page in front in the browser; what is read is never a command (R27) | Built, tested |
| The privileged level: the system's services, with your password through polkit (R28) | Built, tested |
| The AUR packages that wait, in `kavat-fetch`'s health line | Built; tried with a stand-in for `kav` |
| `kavat-top`: the fork of btop, with the system's mode on its title and `K` on a process asking Kavat (R29) | Built, tested |
| Permissions of each level, on the Agent & voice page (R30) | Built, tested |
| The last 24 hours: the collector, `kavat-top --history` and `system.history` (R32) | Built, tested |
| `kavat-top` says what each process is part of: browser, Kavat, desktop, a project | Built, tested |
| The wake word, the lights, recording | Wait for you |

## Phase 3, still open

The last pass by hand (section 22 of the manual tests), remote access tried on the PC, the six AUR packages of D44, and Endgame's aliases.

## What is where

- The last ISO whose whole test suite passed: **the sixth**, built at 23:16 on 28 November, 5.9 GiB. It has everything marked "tested" above.
- The 29 GB Cruzer stick: **has it**, written and compared byte by byte at 00:51 on 29 November. Ready to install from. The old 8 GB stick still has the ISO of 19 November.

## Log

- **29 Nov, 19:55.** The work is paused and saved: `main` has it all, the branch `build-pc-backup` the scripts and notes that lived outside git, and the release `build-cache-2026-11-29` the package of Kavat Chromium. `docs/RESUME.md` says how to start again.
- **29 Nov, 00:51.** The sixth ISO is on the Cruzer stick, the same byte for byte.
- **29 Nov, 00:25.** The sixth ISO passes every test and is being written to the Cruzer stick. A correction: a whole suite is 33 runs, not 34 as the entries below say; none was missing, the count was wrong.
- **28 Nov, 23:25.** The fifth ISO is on the Cruzer stick, the same byte for byte. The sixth is in its tests, which end towards 01:00.
- **28 Nov, 23:13.** Two more pieces of `kavat-top`, built and passing the agent's test, 66 checks: the last 24 hours, kept a line a minute, drawn by `kavat-top --history` and told by Kavat when asked what happened at an hour (R32); and a column that says what each process is part of. The sixth ISO is building with them.
- **28 Nov, 23:00.** The fifth ISO passes every test, 34 runs; the agent's test is 63 checks now, with the permissions, the privileged tool and `K` in `kavat-top`, whose title shows the mode in the test's picture. It is being written to the Cruzer stick.
- **28 Nov, 21:50.** The suite was stopped to fix what a second reading of tonight's code found (R31). The ISO with the fixes is building; its whole suite ends towards 23:30.
- **28 Nov, 21:35.** `kavat-top` says the system's mode on its title. The ISO with everything of tonight is built and its whole suite is running; it ends towards 23:10.
- **28 Nov, 21:30.** The Permissions block of the Agent & voice page is built and tried: Reversible made to ask brings the question, With snapshot and Privileged turned off run nothing and ask nothing. The ISO with everything of tonight is building again with it, and its whole suite follows.
- **28 Nov, 21:12.** A fifth ISO was started and stopped after its install test passed: the fork of btop was ready, so one ISO with everything is built instead, and tested whole.
- **28 Nov, 21:05.** The fork of btop begins: `K` on a process in `kavat-top` opens Kavat's panel with the question about that process asked, and a new tool tells the model what the process is. The fifth ISO passed its boot and install tests; the rest are running.
- **28 Nov, 20:55.** The agent's test passes 61 checks with the page reading, R27 and the privileged level: "start the sshd service" brings the desktop's password question with the exact command; Esc runs nothing, the password runs it. The fifth ISO is building.
- **28 Nov, 20:45.** The fourth ISO passes every test, 34 runs, and is on the Cruzer stick, the same byte for byte. Written and being tried: `browser.page`, which reads the page in front, and R27.
- **28 Nov, 19:10.** The third ISO is on the Cruzer stick, the same byte for byte. The agent's test passes 57 checks on the last pieces; the fourth ISO is being built with them.
- **28 Nov, 18:45.** The third ISO passes every test: 14 on the plain disk and 14 on the encrypted one, with the installs. Going onto the stick.
- **28 Nov, 17:35.** The agent's test on the new packages found two more real faults, both fixed: `kavat-ask` run outside the desktop's session could not see the desktop's shortcuts and gave the system's own keys out a second time; and a tool given two words ("office server") handed them to its helper as two arguments, which memory, the file search and the windows' tools did not take. The third ISO is building.
- **28 Nov, 17:00.** The second ISO: every test of the desktop passes, the NTFS stick among them. The agent's test found memory failing for somebody who never took a note (fixed) and two faults of its own. New, merged and building: a skill's packages, Save as a skill, git over the network behind a switch, six tools for files and the browser, nothing kept in Incognito, the AUR alert.
- **28 Nov, 16:10.** Memory, alerts and the terminal's help tried in the virtual machine, two faults of memory fixed. New: a skill's own key and its triggers (login, a mode, an hour).
- **28 Nov, 15:55.** The model's test ended on the processor and chose Qwen3 4B Instruct; the package, the settings, the design and the mockup say so.
- **28 Nov, 15:50.** Everything built and the ISO made; its first run of the tests found: Kavat's daemon started before the desktop and could not reach Hyprland (real, fixed, R19); the tests' own machine closes badly on this PC under load, the disk watcher got in the way of the NTFS check, and two checks of the agent's test read their answer wrongly (the tests', fixed). Memory, alerts and the terminal's help merged in.
- **28 Nov, 14:00.** The voice works in the virtual machine; the island; the talk key; the model's package and Ollama in the installer; the new tools tried, three small faults fixed.
- **28 Nov, 13:45.** NTFS sticks that were not ejected now mount (`packages/kavat-files/mount_options.conf`); NTFS and exFAT tools in the system. The new stick written with the last tested ISO.
- **28 Nov, 13:20.** This page. Everything up to here pushed.
- **19 Nov.** The whole suite passed on Arch's repositories of 18 November with Chromium 157. D52 to D57 approved and written into the design. The question inside the panel, skills, the Skills page, 79 tools, the voice as written. The PC went down twice under the model's test.
