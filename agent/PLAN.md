# Phase 4: the agent

Kavat is built on OpenJarvis, the open-source stack for an agent on your own machine
(<https://github.com/open-jarvis/OpenJarvis>, Apache 2.0), read at commit `c3ed63f` on
19 November 2026. How it is used is decisions D52 to D57, approved that day and written in
`docs/DESIGN.md`; this is the order of the work.

## The shape

```
 you ── Super+Space, `kavat ask`, the voice
          │  HTTP on this machine, events as they happen
          ▼
 kavat-agent   OpenJarvis, as it comes, one commit: the talk with the model, the loop
          │    over tools, conversations, memory, traces, skills, speech, schedules
          │    + the plugin `kavat`: few tools at a time, exact phrases first, asking again
          │
          ├── Ollama: the model, on the graphics card, within 4 GB
          │
          ▼  MCP, the only source of tools it is given
 kavatd-mcp ── asks you on the desktop when a call changes the system
          ▼
 kavatd        the typed tools, the four levels, the log, the undo. No shell.
          ▼
 the system    kav, kavat-theme, kavat-mode, hyprctl, wpctl…
```

The brain can be wrong, or be talked into something by a page it read: it can still only
call a typed tool, and the daemon and you decide whether it runs. That line was the
design's and does not move.

## What OpenJarvis gives and what is ours

| Part | From OpenJarvis | Ours |
| --- | --- | --- |
| The model | Its engine over Ollama: native tool calls, streaming, context size | The model's choice, by `agent/bench/`; the 4 GB limit; unloading in Gamer |
| The loop | Its `orchestrator` agent and loop guard | A plugin: the five to eight tools that fit, the skills' phrases first, a second try on a malformed call |
| Tools | Its MCP client | `kavatd`, `kavatd-mcp`, every tool's file; none of its own tools |
| Asking you | — | `agent-confirm`, on the desktop, out of the model's sight |
| Skills | Its formats (`SKILL.md`, steps in TOML) and catalogue | The system's skills, whose steps are `kavatd` tools; pressing one does not use the model |
| Memory | Full-text search in SQLite, embeddings through Ollama, facts with a trust mark | What it may read: the system's documents, your notes outside Incognito |
| The log | Its traces in SQLite, a step to a line | `kavatd`'s own log of calls stays the one with the undo |
| Voice | Its speech layer, faster-whisper | Supertonic as a backend, push to talk, the island |
| Schedules, alerts | Its scheduler and operators | What they tell goes to the desktop's notifications; quiet in Gamer |
| Interfaces | Its HTTP API with events | The panel in Kavat Shell, `kavat ask`, the two pages of the settings |

## The order

1. **The door.** `kavatd-mcp`: the daemon's tools as an MCP server, with the question to the
   person. *Built, with its tests.*
2. **The brain, packaged.** `packages/kavat-agent/`: OpenJarvis at its commit, in a folder of
   its own with the Python it asks for, built in the clean chroot; what D54 leaves out, out;
   its settings written for one source of tools; a service of the session, shut in.
   *Built, and tried in the virtual machine.*
3. **The model.** Ollama in the system; the bench on the build PC (D55) to choose it; the
   Modelfile with the context size and how long it stays loaded. *Built: `kavat-model`
   brings the model as the system's files, linked into Ollama's folder, so nothing is
   fetched; Ollama is turned on by the installer; Gamer mode stops the brain and takes
   the model off the card. The test runs on the processor: on the card it took the build
   PC down twice (`docs/PROGRESS.md`, P1).*
4. **The plugin `kavat`**: the tools that fit a request, the phrases, the second try, what
   the system says of itself as context. *The tools that fit and the second try are built
   (`packages/kavat-agent/agent.py`); the fit is by words, and by a search model later.*
5. **`kavat ask`** speaks to the brain; `tests/agent.py` in the virtual machine, with a
   small model on the CPU or a stand-in for the engine. *Built: the test has a stand-in for
   the model and passes.*
6. **The tools grow** from eighteen towards the bench's eighty-five: displays, network,
   notes, files, containers, git, ports, remote access. *A hundred and one now, with `agent-do` behind the
   ones that are more than one command of another program: windows, files, git in a
   project, containers, a port, the browser's tabs and commands, opening and showing a file; git's fetch, pull and push are off until the person turns
   the tools that reach the network on; `browser.page` reads the page in front, and after a
   tool whose answer was written by others a change waits for the person. The privileged level is built, through polkit, with the
   services' tools at it. Left: recording the screen, and privileged tools for disks,
   users and deleting files.*
7. **The panel**, `Super+Space`, in Kavat Shell; the Agent & voice page of the settings.
   *The panel is built: the conversation, each call with its level, and the line to type
   in; and the page of the settings, with the brain's switch, the model and what it
   did, each call with its Undo; and the question of a call that changes the system is
   drawn inside the panel, or asked in the terminal, and is a notification only when
   neither is open; the pinned skills are over the conversation, and the page has the
   voice, the alerts, the memory and the tools that reach the network. Not yet: the answer
   coming word by word, which OpenJarvis gives whole once its agent has finished.*
8. **Skills**: the built-in catalogue, the Skills page, your own. *Built: a skill is a
   file with a name, steps that are calls of `kavatd`'s tools, and a phrase; the daemon
   runs the steps, at the highest level among them, with one question for the whole skill;
   twenty come with the system, yours are in `~/.config/kavat/skills/`; the panel has a
   button for each pinned one, and a phrase typed word for word runs its skill without
   the model; the Skills page of the settings lists them, tries one, pins it, and makes or
   deletes one of your own. A skill of yours has a key of its own, `kavat-ask skills key`, which Hyprland is
   given and which is never one the desktop has, and `when`: login, a mode or an hour
   launches it, the hour as a timer of the session. The packages a skill
   needs are installed first, through `kav` and on a yes; the panel saves what Kavat did
   in several calls as a skill; the Skills page sets a skill's key and trigger; and the
   model runs a skill by its name with the tool `skills.run`.*
9. **The voice**: push to talk, Supertonic, the island with the whiskers. *Built:
   Supertonic is a backend of OpenJarvis' speech layer (`voice.py`), faster-whisper
   listens, both models come in the package and its check says a sentence and hears it
   back; `kavat-voice` is the talk key's program, `Super+A` held; the island is a layer
   of the shell's plugin, with the words followed as they are said. Not yet tried with a
   real microphone and loudspeaker: the virtual machine has neither. Not yet: the wake
   word, the lights, the voice's part of the settings page.*
10. **Memory, the activity log on the page, alerts.** *Built: memory is three tools over
    a notebook of the notes, `kavat`, not OpenJarvis' store, so what Kavat knows is what
    you can read; `kavat-alerts`, on a timer of the session, tells once a day what the
    doctor finds, a full home disk, a failed backup and a busy process, quiet in Gamer;
    `kavat-explain`, on `Ctrl+Shift+X` in Kitty, says what the last command's output
    means, with no tools; the page has the alerts' switch, the memory's count and what is
    asked before. The packages of the AUR asked
    for and not read are among the alerts.*

## Where it stands, 19 November 2026

Tried whole in a virtual machine with a network, with a model of 0.6 billion parameters on
the processor, which is far below what Kavat will run and so a hard test of the help it is
given:

- "What system mode is on?" went through OpenJarvis, Ollama, `kavatd-mcp` and `kavatd`,
  called `mode.get`, and came back "coder", with the call in the daemon's log.
- With OpenJarvis' own orchestrator, "Switch the system to gamer mode" came back as the
  call's arguments written as text, and nothing ran. With Kavat's agent over it, the same
  request ran `mode.set`, with its undo in the log; "Mute the sound" called `volume.mute`
  right; and a question no tool fits was answered with "there is no tool for that".
- "Install the package htop" stopped at the desktop's question, which names the tool and
  the exact command, with Allow and Deny. Deny, or no answer in a minute: nothing runs and
  the model is told so. Allow: the daemon runs it, marked as confirmed.
- The service starts shut in, and its API answers on this machine only.

Found on the way, and next:

- **`kav` asked for the password in a terminal**, and a tool has none: the confirmed install
  ran and stopped at sudo. With no terminal `kav` now asks through polkit, whose question
  the shell draws, once for a run, and pacman does not ask again; a run that only reads
  never brings the question up. Tried in the virtual machine. The daemon's privileged
  level is still a stub: no tool is at it yet.
- **The brain's service did not start for a new user**: the folder it may write in was not
  there yet. The service makes it now, and reads the system's settings when you have none.
- The two packages are in the system, with their services off until it brings a model.
- `volume.mute` failed in the virtual machine, which has no real sound output; to be seen
  on the PC.
- The model's test could not be run: the build PC's own package lists are behind, and
  installing Ollama there means updating that system first (D55).
- OpenJarvis' memory in SQLite needs its Rust part, which is not built yet; the memory
  step will need it.

Each step ends with its tests passing, its lines in `docs/MANUAL-TESTS.md` and a commit.
