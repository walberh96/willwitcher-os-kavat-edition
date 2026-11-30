#!/bin/bash
# Build what is named, the ISO, and run every test.
cd "$(dirname "$0")/.." || exit 1
log=work/logs/suite; mkdir -p $log
if (( $# )); then tools/build-repo.sh "$@" > $log/build-repo.log 2>&1 || { echo "build-repo failed"; tail -n 25 $log/build-repo.log; echo finished; exit 1; }; fi
tools/build-iso.sh > $log/build-iso.log 2>&1 || { echo "build-iso failed"; tail -n 20 $log/build-iso.log; echo finished; exit 1; }
for t in boot install; do tests/$t.py > $log/$t.log 2>&1 < /dev/null; echo "$t : exit $?, $(grep -c '^ok' $log/$t.log) ok"; grep -A3 '^FAIL' $log/$t.log; done
exec work/rest.sh
