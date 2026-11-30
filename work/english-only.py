"""What the system writes is in English only, and the login offers two keyboards."""
import re


def edit(path, pairs):
    text = open(path).read()
    for old, new in pairs:
        assert text.count(old) == 1, (path, text.count(old), old[:70])
        text = text.replace(old, new)
    open(path, 'w').write(text)


def sentence(path, start):
    """The whole sentence of the file that starts with those words."""
    text = open(path).read()
    assert text.count(start) == 1, (path, start)
    at = text.index(start)
    return text[at:text.index('.', at + len(start)) + 1]


# the login screen: two keyboards, and its words in English
edit('greeter/kavat-greeter.toml', [('layouts = ["us", "es", "latam"]', 'layouts = ["us", "es"]')])
edit('greeter/PKGBUILD', [('pkgrel=1', 'pkgrel=2')])
page = 'greeter/theme/greeter.js'
text = open(page).read()
table = text[text.index('    const TEXTS = {'):text.index('    const $ = ')]
edit(page, [
    (table,
     '    const TEXTS = {\n'
     '        session: "Session", keyboard: "Keyboard", wrong: "That password is not right",\n'
     '        suspend: "Suspend", restart: "Restart", shutdown: "Switch off", battery: "Battery",\n'
     '    };\n\n'),
    ('        texts: TEXTS.en,\n', '        texts: TEXTS,\n'),
    ('        const short = language.slice(0, 2).toLowerCase();\n        state.texts = TEXTS[short] || TEXTS.en;\n', ''),
    ('        document.documentElement.lang = short;\n', ''),
])
text = open(page).read()
assert 'TEXTS.en' not in text and 'Sesión' not in text

# the password dialog of kavat-theme boot
policy = 'themes/org.kavat.theme.policy'
text = open(policy).read()
text, taken = re.subn(r'    <(description|message) xml:lang="es">.*</\1>\n', '', text)
assert taken == 2
open(policy, 'w').write(text)
edit('themes/PKGBUILD', [('pkgrel=5', 'pkgrel=6')])

# the design
design = 'docs/DESIGN.md'
edit(design, [
    (sentence(design, 'Todo lo propio (instalador, greete'),
     'Todo lo propio (instalador, greeter, shell, `kav` y agente) trae sus textos en inglés, y solo en inglés: lo decidiste el 13 de noviembre de 2026.'),
    (' Los textos del menú van en inglés; en español, más adelante.', ' Los textos del menú van en inglés.'),
    (' Los textos van en inglés o en español según el idioma del sistema.', ' Los textos van en inglés; el reloj y la fecha siguen el formato del sistema. Ofrece dos teclados, `us` y `es`.'),
    ('- **Lo que pesa**: Qt WebEngine y lo que arrastra añaden unos 190 MB a la descarga y unos 800 MB al sistema instalado, que antes no llevaba Qt.\n', ''),
    ('; el tema propio de cada usuario; elegir el idioma en el login; y el bloqueo', '; el tema propio de cada usuario; y el bloqueo'),
])

# the rules of the repository
edit('CLAUDE.md', [
    ('- `README.md` y el mockup van en inglés. `docs/DESIGN.md`, `docs/PENDING.md` y `reports/` van en español.',
     '- Todo lo que se escribe en el repo y en el sistema va en inglés: código, comentarios, mensajes, textos de la interfaz, commits y documentos. El sistema no lleva textos propios en otro idioma.\n'
     '- `docs/DESIGN.md`, `docs/PENDING.md`, `reports/` y este archivo se escribieron en español antes de esa regla, del 13 de noviembre de 2026, y están pendientes de pasar a inglés. Hasta entonces, lo que se les añada sigue su idioma, para no dejarlos a medias.\n'
     '- Teclados: `us` por defecto y `es`. Ninguno más.'),
])
print('done')
