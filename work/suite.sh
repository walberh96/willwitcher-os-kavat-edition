#!/bin/bash
# Build what is named, then the ISO, then every test; one line of result for each.
# usage: work/suite.sh [package-folder ...]
cd "$(dirname "$0")/.." || exit 1
log=work/logs/suite
mkdir -p "$log"
if (( $# )); then
  tools/build-repo.sh "$@" > "$log/build-repo.log" 2>&1 || { echo "build-repo failed"; tail -n 20 "$log/build-repo.log"; exit 1; }
fi
tools/build-iso.sh > "$log/build-iso.log" 2>&1 || { echo "build-iso failed"; tail -n 20 "$log/build-iso.log"; exit 1; }
failed=0
run() {
  local name="${*// /}"
  "tests/$1.py" "${@:2}" > "$log/$name.log" 2>&1 < /dev/null
  local status=$?
  echo "$* : exit $status, $(grep -c '^ok' "$log/$name.log") ok"
  grep -A3 '^FAIL' "$log/$name.log"
  (( status )) && failed=1
}
run boot
run install
run theme
run startup
run kav
run find
run snapshots
run safemode
run install --encrypt
run theme --encrypted
run startup --encrypted
run kav --encrypted
run find --encrypted
run snapshots --encrypted
run safemode --encrypted
exit $failed
