#!/usr/bin/env python3
"""The blocker has to be loaded from a folder Chromium can write in, and under a fixed identity."""
OLD_ID, NEW_ID = 'emgekdnmdmmklopagkgldbpfppgfgfhi', 'ofdabgbaeilkjjdadjindcdlfonikhmo'
KEY = ('MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAxC5eQhmzwuSpNaORA0twrAcAJFTKym4YqjaCQRm5q6qiZwQeNmpyjJotm5q8+u7ojW9RSdYJBdlI1kM+4ARCA1EiQMpKBW318hNgXX2ETD3bUOpFrNfZHGpilM4XN5lY9PGheqEfp7yRWDknw4rWjr+k6C/olbSJ0HRGMsOxnr80NUTQ0/hJvC69GQBHI1d0bhCAfwkLHLIncM6XM0+Sohqmdv1HuVQGR4l2Ci5hs+0eKl0nXr/dQcfx7o/k7M9nmoqAkZOknEkyUFKyonQsp/LDUuqTAot2vQHoZbV2bNGSQKZdDWbci3Wlf/ZeI4VHNkPpk8kDovGlw3H+gg4piQIDAQAB')


def edit(path, pairs):
    text = open(path).read()
    for old, new in pairs:
        assert old in text, (path, old[:70])
        text = text.replace(old, new)
    open(path, 'w').write(text)


for path in ('packages/kavat-browser/policies.json', 'packages/kavat-settings/settings/panel.luau', 'tests/browser.py'):
    edit(path, [(OLD_ID, NEW_ID)])

edit('packages/kavat-browser/kavat-browser', [
    ('''data="${XDG_CONFIG_HOME:-$HOME/.config}/kavat-browser"
extensions=/usr/share/kavat-browser/extensions
''', '''data="${XDG_CONFIG_HOME:-$HOME/.config}/kavat-browser"
# The two extensions come with the system, but Chromium writes beside an extension it loads
# from a folder, so they are loaded from a copy in your own, made again when the system's change.
system=/usr/share/kavat-browser
extensions="${XDG_DATA_HOME:-$HOME/.local/share}/kavat-browser/extensions"
if ! cmp -s "$system/version" "$extensions/version" 2> /dev/null; then
  mkdir -p "$extensions"
  rsync -a --delete "$system/extensions/" "$extensions/"
  cp "$system/version" "$extensions/version"
fi
'''),
])
edit('packages/kavat-browser/PKGBUILD', [
    ("'python' 'xdg-user-dirs' 'xdg-desktop-portal')", "'python' 'rsync' 'xdg-user-dirs' 'xdg-desktop-portal')"),
    ('''  chmod -R u=rwX,go=rX "$pkgdir/usr/share/kavat-browser"''',
     '''  # the blocker gets a name that does not depend on the folder it is loaded from, so that
  # the policies can speak to it: a key in its manifest, which is all that names an extension
  python3 - "$pkgdir/usr/share/kavat-browser/extensions/ublock/manifest.json" << 'END'
import json, sys
manifest = json.load(open(sys.argv[1]))
manifest["key"] = "%s"
json.dump(manifest, open(sys.argv[1], "w"), indent=2)
END
  # what tells a user's copy of the extensions that the system's changed
  echo "$pkgver-$pkgrel $_ubol" > "$pkgdir/usr/share/kavat-browser/version"
  chmod -R u=rwX,go=rX "$pkgdir/usr/share/kavat-browser"''' % KEY),
    ("makedepends=('librsvg')", "makedepends=('librsvg' 'python')"),
    ('pkgrel=1', 'pkgrel=2'),
])
edit('tests/browser.py', [
    ("'ls /usr/share/kavat-browser/extensions/ublock/manifest.json /usr/share/kavat-browser/extensions/kavat/icon.png | wc -l')",
     "'ls /usr/share/kavat-browser/extensions/ublock/manifest.json /usr/share/kavat-browser/extensions/kavat/icon.png | wc -l')"),
])
print('fixed')
