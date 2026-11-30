# What was only on the build PC

The build PC's disk was given to another project on 29 November 2026. `main` has the
whole system; this branch keeps what lived outside git there, as it was, unreviewed:

- `work/`: the scripts of the `work/` folder. `all.sh` builds the ISO and runs every test,
  `rest.sh` the tests after the first install, `night5.sh` both under `systemd-inhibit`;
  `last-suite.out` is what the last whole suite printed. The rest are one-off scripts.
- `work/vm/`: the helpers that keep a machine running to try things by hand: `keep.py`,
  `run.py`, `put.py`, `keys.py`, `live.py`.
- `claude-memory/`: Claude's notes of the project, in Spanish: the plans of the phases
  and what was learnt. They go in
  `~/.claude/projects/<the project's folder, with - for />/memory/`.

`docs/RESUME.md` on `main` says how to take the project up again.
