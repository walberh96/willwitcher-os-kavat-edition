#!/bin/bash
# The tests that come after the first install, one line of result for each.
cd "$(dirname "$0")/.." || exit 1
log=work/logs/suite
run() {
  local name="${*// /}"
  "tests/$1.py" "${@:2}" > "$log/$name.log" 2>&1 < /dev/null
  echo "$* : exit $?, $(grep -c '^ok' "$log/$name.log") ok"
  grep -A3 '^FAIL' "$log/$name.log"
}
for t in theme startup kav find editor files notes settings modes desktop backup browser agent snapshots safemode; do run $t; done
run install --encrypt
for t in theme startup kav find editor files notes settings modes desktop backup browser agent snapshots safemode; do run $t --encrypted; done
echo finished
