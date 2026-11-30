#!/bin/bash
# Run the tests named, as work/suite.sh does: work/tests.sh install theme "install --encrypt"
cd "$(dirname "$0")/.." || exit 1
log=work/logs/suite; mkdir -p "$log"; failed=0
for t in "$@"; do
  read -r -a words <<< "$t"
  name="${t// /}"
  "tests/${words[0]}.py" "${words[@]:1}" > "$log/$name.log" 2>&1 < /dev/null
  status=$?
  echo "$t : exit $status, $(grep -c '^ok' "$log/$name.log") ok"
  grep -A3 '^FAIL' "$log/$name.log"
  (( status )) && failed=1
done
exit $failed
