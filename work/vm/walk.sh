#!/bin/bash
cd "$(dirname "$0")"
R() { timeout 40 python3 run.py "$@"; }
K() { timeout 30 python3 keys.py "$@"; }
R 'chmod 755 /usr/bin/kavat-find'
K press esc
R -u tester 'mkdir -p ~/Documents && printf "first line\nthe kavathaystack is here\n" > ~/"Documents/quarterly kavatneedle.txt"'
K press super shift f; sleep 3; K type kavatneedle; sleep 2; python3 run.py --picture /tmp/find2.png; K press enter; sleep 3
R -u tester 'pgrep -a nvim; hyprctl --instance 0 clients | grep class:; pkill -x nvim'
K press super shift f; sleep 3; K press ctrl f; sleep 2; K type /etc/os-release; sleep 2; python3 run.py --picture /tmp/find3.png; K press ctrl y; sleep 2
R -u tester 'wl-paste -n; echo; hyprctl --instance 0 clients | grep class:'
K press super shift f; sleep 3; K press ctrl f; sleep 1; K press ctrl f; sleep 2; K type kavathaystack; sleep 2; python3 run.py --picture /tmp/find4.png; K press enter; sleep 3
R -u tester 'pgrep -a nvim; pkill -x nvim; zsh -ic "bindkey \"^I\"" 2>&1 | tail -1'
