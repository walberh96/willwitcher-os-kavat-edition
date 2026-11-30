#!/bin/bash
# Build some packages in a second copy of the clean chroot, while a long build has the
# first: work/side.sh <folder> ...   Each one's result is a line of work/logs/side.out.
cd "$(dirname "$0")/.." || exit 1
. tools/lib.sh
: > work/logs/side.out
for dir in "$@"; do
  name="$(sed -n "s/^pkgname=//p" "$dir/PKGBUILD" | tr -d "'\"")"
  rm -f "$repo/$name"-[0-9]*.pkg.tar.zst
  (cd "$dir" && PKGDEST="$repo" LOGDEST="$root/work/logs" nice makechrootpkg -c -u -l side -r "$root/work/chroot" -D "$repo") > "work/logs/side-$name.log" 2>&1
  echo "$name: exit $?" >> work/logs/side.out
  rm -f "$repo"/kavat.db* "$repo"/kavat.files*
  repo-add -q "$repo/kavat.db.tar.zst" "$repo"/*.pkg.tar.zst >> work/logs/side.out 2>&1
done
echo finished >> work/logs/side.out
