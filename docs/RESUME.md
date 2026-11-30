# Taking the project up again

Written on 29 November 2026, when the build PC's disk was given to another project. The
work stopped at a clean point: nothing was building, the tests of the last ISO had passed,
and everything was pushed. This page says what is where and how to start again on a new
machine.

## What is on GitHub

- **`main`**: the whole system, the design, the tests and the documents. Nothing of the
  source lived only on the build PC. [`PROGRESS.md`](PROGRESS.md) says where the work
  stands and what waits for you; [`../agent/PLAN.md`](../agent/PLAN.md) the order of phase 4.
- **The branch `build-pc-backup`**: what lived outside git on the build PC, as it was: the
  scripts of `work/`, among them the one that builds the ISO and runs every test, the
  helpers that keep a virtual machine running to try things by hand, and Claude's notes of
  the project. Its README says what each is.
- **The release `build-cache-2026-11-29`**: the package of Kavat Chromium, whose build
  takes about six hours. Its notes have its sha256.

## What was not kept, and how it comes back

| What | How it comes back |
| --- | --- |
| The ISO, 5.9 GiB, too large for GitHub and with Widevine in it, which is Google's to hand out | It is on the 29 GB Cruzer stick: the sixth ISO, of 28 November, which passed every test. Keep the stick. Or build it again, below |
| The other packages of `out/repo/` | `tools/build-repo.sh` builds them all, in about two hours; the model, 2.4 GB, is fetched from Ollama's library by its package |
| `vendor/`: the cache of Arch's packages, OpenJarvis' source, Noctalia's | Fetched again by the builds. OpenJarvis is read at the commit `packages/kavat-agent/PKGBUILD` names |
| `work/btop/`, `work/shell-src/`, `work/chromium/`: sources with the patches applied, to make the next patch against | Each is the upstream release with the patches of its package applied in order, as its `PATCHES.md` or CLAUDE.md says |
| The virtual disks and the pictures of the tests | The tests make them again |

## Starting again

1. A PC with Arch or a system built on it, with `devtools`, `qemu-desktop`, `edk2-ovmf`,
   `swtpm`, `gh` and Rust, and sudo. Some 150 GB free. The packages and the ISO are built
   inside clean Arch chroots, never with the host's `pacman`.
2. Clone the repository. `git worktree add ../backup build-pc-backup` brings the backup
   branch beside it; copy its `work/` into the clone's `work/`, and its `claude-memory/`
   where its README says, so that Claude starts with what it had learnt.
3. `gh release download build-cache-2026-11-29 --dir out/repo`, so that Chromium is not
   built again.
4. `systemd-inhibit --what=sleep:idle tools/build-repo.sh`, then `work/night5.sh`, which
   builds the ISO and runs the whole suite, 33 runs, into `work/logs/suite.out`. All of
   them passing is the state the work was left in.
5. Read [`PROGRESS.md`](PROGRESS.md), "What waits for you", and
   [`PENDING.md`](PENDING.md).

## Where the work was left

Phase 4, the agent, with phase 3 still open. The last pieces built and tested: Kavat reads
the page in front in the browser, what it reads is never a command, the privileged level
with the password, the permissions of each level, and `kavat-top` with `K`, the mode, the
column Part of and the last day's history. Next without you: the services and the history
as tabs of `kavat-top`. With you: the graphics card (P1 in the progress page), hearing the
voice, the wake word, the lights, recording, and what is left of phase 3.
