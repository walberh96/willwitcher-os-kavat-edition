#!/bin/bash
# Put the browser's files of the working tree into the exploration machine: browser-push.sh <n>
# n is a number that makes the extension's version new, so the browser reads it again.
cd "$(dirname "$0")/../.." || exit 1
n=${1:-9}
python3 work/vm/run.py 'mkdir -p /tmp/kb/extension' > /dev/null
python3 work/vm/put.py packages/kavat-browser/extension/* /tmp/kb/extension | tail -1
python3 work/vm/put.py packages/kavat-browser/{kavat-browser,browser-host,browser.toml} /tmp/kb | tail -1
python3 work/vm/run.py "cp /tmp/kb/extension/* /usr/share/kavat-browser/extensions/kavat/ && sed -i 's/\"version\": \"[0-9.]*\"/\"version\": \"0.1.0.$n\"/' /usr/share/kavat-browser/extensions/kavat/manifest.json && echo push-$n > /usr/share/kavat-browser/version && install -m755 /tmp/kb/kavat-browser /usr/bin/kavat-browser && install -m755 /tmp/kb/browser-host /usr/lib/kavat/browser-host && install -Dm644 /tmp/kb/browser.toml /home/tester/.config/kavat/browser/browser.toml && chown -R tester: /home/tester/.config/kavat && grep version /usr/share/kavat-browser/extensions/kavat/manifest.json"
