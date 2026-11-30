#!/bin/bash
# Build what is named, the ISO, and install it on the test disk.
cd "$(dirname "$0")/.." || exit 1
log=work/logs/suite; mkdir -p $log
tools/build-repo.sh "$@" > $log/build-repo.log 2>&1 || { echo "build-repo failed"; tail -n 25 $log/build-repo.log; exit 1; }
tools/build-iso.sh > $log/build-iso.log 2>&1 || { echo "build-iso failed"; tail -n 20 $log/build-iso.log; exit 1; }
tests/install.py > $log/install.log 2>&1 < /dev/null; echo "install: exit $?, $(grep -c '^ok' $log/install.log) ok"; grep -A3 '^FAIL' $log/install.log
echo finished
