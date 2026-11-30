#!/bin/bash
# fetch.sh: download the packages listed in need.txt (repo/file size) from the pinned Arch snapshot
cd "$(dirname "$0")/pkgs"
cache=../../../vendor/pacman-cache
while read -r path size; do
  file=${path#*/}; repo=${path%%/*}
  for f in "$file" "$file.sig"; do
    [[ -s $f ]] && continue
    if [[ -s $cache/$f ]]; then cp "$cache/$f" .; continue; fi
    echo "https://archive.archlinux.org/repos/2026/11/11/$repo/os/x86_64/$f"
  done
done < ../need.txt > urls.txt
xargs -a urls.txt -r -P 6 -n 1 curl -sS -f -L -O --retry 3
ls | grep -vc 'sig$\|urls'
