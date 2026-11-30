#!/bin/bash
# Every package again, the ISO and every test.
cd "$(dirname "$0")/.." || exit 1
log=work/logs
systemd-inhibit --what=sleep:idle tools/build-repo.sh > $log/suite-build-all.log 2>&1 || { echo "build of all packages failed"; tail -n 30 $log/suite-build-all.log; echo finished; exit 1; } > $log/suite.out
systemd-inhibit --what=sleep:idle work/all.sh > $log/suite.out 2>&1
