"""Puts zsh and the terminal's tools in the documents: run once the tests pass."""


def edit(path, pairs):
    text = open(path).read()
    for old, new in pairs:
        assert text.count(old) == 1, (path, text.count(old), old[:70])
        text = text.replace(old, new)
    open(path, 'w').write(text)


edit('docs/DESIGN.md', [
    ("- Abrir una terminal tiene un presupuesto de tiempo que se mide en cada cambio de configuración. Propuesta: menos de 100 ms.\n",
     "- Abrir una terminal tiene un presupuesto de tiempo que se mide en cada cambio de configuración. Propuesta: menos de 100 ms.\n"
     "\n"
     "**Cómo está hecho.** Desde la fase 3, en `packages/kavat-shell-config/`, y medido en `tests/install.py`:\n"
     "\n"
     "- **zsh es el shell de quien crea el instalador.** La configuración del sistema está en `/etc/zsh/zshrc`; tu `~/.zshrc` se lee después y manda. La sesión en vivo sigue con bash.\n"
     "- **El prompt** es un archivo de starship, `/usr/share/kavat/starship.toml`: usuario, carpeta, rama y el `❯`, verde o rojo. Usa los colores de la terminal, así que sigue al tema. La rama se lee de los archivos del repositorio, sin lanzar git. Si tienes `~/.config/starship.toml`, se usa el tuyo.\n"
     "- **Dos plugins**, cargados directamente: sugerencias del historial y colores al teclear. La lista de completaciones se calcula una vez al día y se guarda.\n"
     "- **Con el shell llegan** zoxide (`z`), lsd en el lugar de `ls`, fzf en `Ctrl+R` y `Ctrl+T`, ripgrep, fd, bat y jq. El historial se comparte entre terminales y no guarda repetidos.\n"
     "- **El presupuesto se cumple**: la prueba abre el shell cinco veces y exige que la más rápida baje de 100 ms.\n"
     "- **Queda para más adelante**: los alias y las funciones heredadas de Endgame, y la página Shell del panel.\n"),
])
edit('README.md', [
    ("Icons, the cursor and the rest of the apps do not follow the theme yet,",
     "The terminal's shell is zsh, with the system's prompt and its everyday tools, and it opens in under 100 ms. Icons, the cursor and the rest of the apps do not follow the theme yet,"),
])
edit('CLAUDE.md', [
    ("Hyprland va sin modificar y el shell es `kavat-shell`, Noctalia con un parche que le quita el ping;",
     "Hyprland va sin modificar, el shell es `kavat-shell`, Noctalia con un parche que le quita el ping, y la terminal abre zsh con el prompt del sistema;"),
])
print('done')
