#!/bin/bash
# The ISO and every test, with what is built.
cd "$(dirname "$0")/.." || exit 1
systemd-inhibit --what=sleep:idle work/all.sh > work/logs/suite.out 2>&1
