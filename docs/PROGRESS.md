# Willwitcher-OS Kavat Edition — Progress

Updated on 28 November 2026, 13:45 · [Design document](DESIGN.md) · [Pending decisions](PENDING.md) · [Manual tests](MANUAL-TESTS.md) · [Phase 4 plan](../agent/PLAN.md)

This page is kept for reading on a phone: where the work stands, what was decided without you and waits for your look, and what is next. It is brought up to date and pushed after each step.

## Now

**Working on:** the model's test on the processor, then Ollama and the model inside the system.

**Next, in order:**

1. ~~A USB stick in NTFS mounts by itself~~ — done, see P2.
2. The model's test, on the processor (see "Problems" below), and the model chosen.
3. Ollama and the model inside the system.
4. The voice built and tried: listening, speaking, the talk key.
5. Every package built, the ISO, the whole of the tests, the new ISO on the stick.
6. The rest of phase 4: the voice's island, memory, alerts, the rest of the Agent & voice page, the remaining tools.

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
| R9 | `tests/kav.py` now accepts `--noconfirm` in what `kav undo` shows. | It is what pacman really wrote down when nobody is at a terminal. |

## Phase 4, the agent

| Part | State |
| --- | --- |
| `kavatd`, the daemon with the typed tools | Built, tested. 79 tools; the last 32 not yet tried in the virtual machine |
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
| The model chosen by the test | **Not yet.** Qwen3.5 4B got 148, 146 and 148 of 176 (84 %) and 3.14 GiB of the card before the PC went down |
| Ollama and the model in the system | Not yet |
| The voice | Written, **not built or tried** |
| The voice's island under the bar | Not yet |
| Memory | Not yet |
| Alerts | Not yet |
| Help in the terminal | Not yet |

## Phase 3, still open

The last pass by hand (section 22 of the manual tests), remote access tried on the PC, the six AUR packages of D44, and Endgame's aliases.

## What is where

- The last ISO whose whole test suite passed: 18 November's packages, built on 19 November, with Kavat Chromium 157.
- Both sticks have that ISO: the old 8 GB one and the new 29 GB Cruzer, written and compared byte by byte on 28 November. It does **not** have the NTFS fix yet: the next ISO will.

## Log

- **28 Nov, 13:45.** NTFS sticks that were not ejected now mount (`packages/kavat-files/mount_options.conf`); NTFS and exFAT tools in the system. The new stick written with the last tested ISO.
- **28 Nov, 13:20.** This page. Everything up to here pushed.
- **19 Nov.** The whole suite passed on Arch's repositories of 18 November with Chromium 157. D52 to D57 approved and written into the design. The question inside the panel, skills, the Skills page, 79 tools, the voice as written. The PC went down twice under the model's test.
