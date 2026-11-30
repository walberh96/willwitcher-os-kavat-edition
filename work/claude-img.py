p = 'CLAUDE.md'
s = open(p).read()
old = "The two diagrams of the design document are images in `docs/img/`. The roadmap one comes from `docs/img/roadmap.html`: that file is edited and captured with headless Chromium, at 672×466 and scale 2. The architecture one has no source in the repository: if it changes, it is redrawn."
new = "The two diagrams of the design document are images in `docs/img/`, each made from the HTML file of the same name beside it: that file is edited and captured with headless Chromium at scale 2, with `--system-font-family=Inter`. The roadmap is 672×466 and the architecture 672×412."
assert s.count(old) == 1
open(p, 'w').write(s.replace(old, new))
