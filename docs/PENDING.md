# Willwitcher-OS Kavat Edition — Pending decisions

Updated on 19 November 2026 · [Design document](DESIGN.md) · [Interactive mockup](mockup/index.html)

## How it works

Only what waits for your decision is here. Everything else lives in the [design document](DESIGN.md) and in the mockup.

- **If you approve something**, it goes to the design document and to the mockup, and leaves this file.
- **If you reject it**, it is deleted from here and is not asked again.
- **To answer**, the number in the chat is enough ("D1 yes, D5 no"), or write the answer next to the decision in this file.

## Summary

Six decisions wait, all of phase 4, the agent. You asked for OpenJarvis as Kavat's base on 19 November 2026 and for the work to start; these are how it was taken, each with what I recommend and am building on. Say no to one and that part is redone.

| | Decision | Recommended |
| --- | --- | --- |
| D52 | How OpenJarvis is Kavat's base | It is the brain, as it comes; `kavatd` stays the only way to the system |
| D53 | The voice | OpenJarvis' speech layer, with Supertonic added to it; VoiceStudio is left out |
| D54 | What of OpenJarvis is left out or turned off | Its shell and code tools, its cloud engines and fallback, its analytics and update check |
| D55 | Ollama and the model on the build PC | Install Ollama there to run the model's test |
| D56 | Kavat turning the machine off | It asks first, as it does for a package |
| D57 | Arch's repositories as they were on 18 November | Yes: Chromium 157 needs it |

## D52 · How OpenJarvis is Kavat's base

OpenJarvis (<https://github.com/open-jarvis/OpenJarvis>, Stanford, Apache 2.0) was read whole on 19 November 2026, at commit `c3ed63f`. What it is: a framework in Python for an agent on your own machine, with an engine layer over Ollama, agents that loop over tools, a registry of tools, memory, traces, skills, speech, a scheduler, a server with an HTTP API and a learning loop. It is at version 1.0.2, still marked alpha, with some eight thousand tests.

**Recommended: OpenJarvis is the brain and `kavatd` is the hands.**

- OpenJarvis runs as it comes, as a service of your session, fixed at one commit like everything else in the system. It gives Kavat what was still a stub or unbuilt: the talk with the model, the loop over tools, the conversations kept, the memory, the traces, the skills, the voice, the scheduled work and the API the panel and `kavat ask` speak to.
- It is given **one** source of tools: `kavatd`, through MCP, which OpenJarvis speaks. `kavatd-mcp` is that door, and is built. Every tool is still typed, at its level, checked, logged and undoable by the daemon; a call that changes the system is confirmed by you on the desktop, where the model can neither see the question nor answer it.
- What Kavat needs and OpenJarvis lacks is added the way OpenJarvis is extended, as a plugin of ours registered in its own registries, not as a fork: showing the model only the few tools that fit a request, the exact phrases of the skills before the model, and asking again when a small model writes a call wrong. OpenJarvis shows every tool every time and gives up on a malformed call; both were in Kavat's design already.
- So nothing of the design's rules changes: no shell, four levels, the log, offline. What changes is who does the thinking part, which was not written.

**Why not the other ways.**

- *Port its ideas into `kavatd` in Rust and use its Rust crates.* Its Rust side is an accelerator for the Python, not a second implementation: the Rust agents are one-turn stubs, the Rust Ollama engine lacks the context size and the thinking switch, and none of the crates is published. It would be writing the brain ourselves with OpenJarvis as reading. That is not using it as the base.
- *Use OpenJarvis' own tools.* They include a shell, a Python interpreter in its own process and file writing with no folder limit, and its `ask` answers yes to every confirmation by itself. That is the opposite of the design.

**What it costs.** A Python of its own (OpenJarvis asks for 3.11 to 3.13 and Arch has 3.14), some 400 MB installed before the voice, dependencies it does not need for this and that come along, and a project that moves fast: each new version is read before it is taken.

**If no:** the brain is written in `kavatd`, in Rust, with OpenJarvis as the reference for how.

## D53 · The voice

The design gave the voice to VoiceStudio, with Parakeet to listen and Supertonic to speak. OpenJarvis has a speech layer of its own: faster-whisper to listen, on the CPU, and Kokoro to speak, which needs PyTorch and parts under the GPL.

**Recommended:** the voice goes through OpenJarvis' speech layer, so that there is one stack and not two. Listening is faster-whisper as it comes. Speaking is Supertonic-3 with the voice F2, which is already Kavat's voice in the tour, added as one more of its speech backends; Kokoro and PyTorch are not installed. VoiceStudio and its AGPL are left out. Push to talk, which OpenJarvis does not have, is ours: the key records, and what was said is sent to its API.

**If no:** VoiceStudio as designed, beside OpenJarvis, and the two are joined by `kavatd`.

## D54 · What of OpenJarvis is left out or turned off

**Recommended:**

- **Its tools that run commands or code are not there**: `shell_exec`, `repl`, `code_interpreter`, the Docker ones, `db_query`, `file_write`, `apply_patch`, `agent_spawn`, `skill_manage`. Not turned off in a setting: taken out of the package, so that nothing can turn them on.
- **No cloud.** Its cloud engines are not installed, and its falling back to any engine that answers when Ollama does not is patched out: with no local model, Kavat says so.
- **Nothing sent, nothing fetched.** Its analytics (PostHog, off by default but there) and its check for new versions on PyPI are taken out. The channels and connectors that need accounts are not set up; they can be, one by one, later.
- **Its learning loop and its evaluations stay off**: they want a cloud model as teacher or a large GPU. The traces are kept, which is what a later fine-tuning would need.
- **Its service runs shut in**: a unit of your session that can write only in its own folder and reach only this machine.

**If no to a part:** that part is installed as it comes.

## D55 · Ollama and the model on the build PC

The model has not been run yet: the 176 cases of `agent/bench/` are waiting, and now OpenJarvis' own recommender says a card with 4 GB for the agent should run Qwen3.5 2B, not the 4B the design chose from reports. Only the test settles it, and it needs Ollama and four models, about 10 GB, on the build PC, with the graphics card.

**Recommended:** yes. Ollama from Arch's package would be installed there with the host's pacman, which the project's rule keeps for what does not end up in the system, and this does not. I tried to fetch a tool into my own folder to try OpenJarvis on the build PC and was stopped, rightly: so this one is asked.

**If no:** the model stays the design's choice until the installed PC can run the test.

## D56 · Kavat turning the machine off

The design's table of tools has shutting down and restarting at the level that runs at once, with locking and suspending. A small model that misheard "restart the service" would close everything that is open, and there is no undoing that.

**Recommended:** the two wait for your Allow on the desktop, as installing a package does; locking and suspending still run at once. It is built that way.

**If no:** they run at once, as the table has them: one word in `agent/kavatd/tools/session.toml`.

## D57 · Arch's repositories as they were on 18 November

Arch moved to Chromium 157, and it needs a Rust newer than the one of 11 November, the day the system was fixed to. `iso/arch-snapshot` moved a week, to 18 November 2026: the kernel and Mesa come a minor version newer, Hyprland is the same. Every package was built again on it and the whole of the tests run; what they say is in the last report.

**Recommended:** yes. A browser a version behind misses its security fixes.

**If no:** the date goes back to 11 November and Kavat Chromium stays at 156 until the next move.

Settled on 16 November 2026:

- **D51**, the browser in Incognito mode: the blocker is always there, in Incognito more than anywhere. The browser of the mode is one apart, with the system's extensions as always and its settings in memory, closed and deleted on leaving the mode; Chromium's private windows, where no extension runs, are not what the mode opens. A blocker that is part of the browser itself, and not an extension, comes with the Chromium compiled here (D46).
- **D50**, remote access: yes, as proposed. Tailscale, the SSH server and Sunshine behind one switch, off as the system comes, on a page of its own; Tailscale's servers coordinate, with a field for a server of yours, and the terminal comes in with your keys. It is in the design document, under "Security and recovery".
- **D45**, the aliases and functions from Endgame, gone over: two for now, `port-kill <port>` and `y`, Yazi's wrapper. They are in the design document, under "Preinstalled software".
- **D46**, Kavat Browser's last part, which needs Chromium compiled: yes, it is compiled here. It was known from the start.
- **D47**, the network said in the installer: as the mockup draws it, on the bar of the live session; and the bar's network widget, there and on the installed system, opens the Network page when pressed. The installer's side bar does not say it, and nothing is asked of a mirror.
- **D48**, logging in by itself and the keyring: nothing asks for a password after that login. It is chosen in the installer, on the page where the password is set; that person's passwords are kept in a keyring with no password.
- **D49**, a VPN from its provider's file: yes, and Proton VPN's own app is an option too, in the installer, on the Network page and as the VPN of Incognito.

Settled on 15 November 2026:

- **D44**, the six AUR packages of the Development category (claude-code, supabase, stripe-cli, the Android SDK with its emulator, watchman and maestro): yes, reviewed one by one for kav's list, after the manual tests. Until then the installer's Software page offers only what is in Arch's repositories.
- **D45**, the aliases and functions from Endgame: they are in the `.zshrc` of <https://github.com/walberh96/willwitcher-OS-Endgame>, which may be read. They are left for later: many of them will be changed and some added first. Their place is ready, `~/.config/kavat/aliases.zsh`.
- **D41**, covers and pictures that come from the network: left as it is, not fetched.
- **D42**, `kavat-fetch` and `kavat-top` without forks: fastfetch stays without a fork for good; btop is forked in phase 4, with the agent.
- **D43**, the installer's steps: Calamares' own nine are kept, and the design and the mockup list them.

Settled on 14 November 2026:

- **D37**, the settings panel as a plugin of the shell or as C++ inside it: what counts is that the panel ends up as the mockup draws it, whatever it takes. It is built as a plugin as far as a plugin reaches that, and in C++ where it does not.
- **D38**, ripdrag now that Yazi drags by itself: dropped. Dragging is Yazi's own.
- **D39**, a name of its own for the shell: yes. It is Kavat Shell, with the command `kavat-shell`.
- **D40**, what the shell fetched from the network when it started: all of it removed or turned off. What was found and what was done is in the design document, under "Desktop".
