#!/bin/bash
# The night of 19 November: Kavat Chromium 157 on the snapshot of 18 November, then every
# package again on that snapshot, the ISO and every test.
cd "$(dirname "$0")/.." || exit 1
log=work/logs
date '+started %F %T' > $log/chromium.log
systemd-inhibit --what=sleep:idle tools/build-repo.sh packages/kavat-chromium >> $log/chromium.log 2>&1
code=$?
echo "exit $code $(date '+%F %T')" >> $log/chromium.log
if (( code )); then echo "chromium failed" > $log/suite.out; exit 1; fi
systemd-inhibit --what=sleep:idle tools/build-repo.sh > $log/suite-build-all.log 2>&1 || { echo "build of all packages failed"; tail -n 25 $log/suite-build-all.log; echo finished; exit 1; } > $log/suite.out
systemd-inhibit --what=sleep:idle work/all.sh > $log/suite.out 2>&1
