#!/bin/bash
# After the build that is running: the last package, the ISO and every test.
cd "$(dirname "$0")/.." || exit 1
log=work/logs
while pgrep -f 'build-repo.sh kavat-[m]odel' > /dev/null; do sleep 10; done
systemd-inhibit --what=sleep:idle tools/build-repo.sh kavat-modes > $log/suite/build-repo6.log 2>&1 || { echo "build failed"; tail -n 30 $log/suite/build-repo6.log; echo finished; exit 1; } > $log/suite.out
systemd-inhibit --what=sleep:idle work/all.sh > $log/suite.out 2>&1
