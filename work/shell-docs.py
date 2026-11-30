"""Puts the fork of Noctalia in the documents: run once, after the commit of kav."""


def edit(path, pairs):
    text = open(path).read()
    for old, new in pairs:
        assert text.count(old) == 1, (path, text.count(old), old[:70])
        text = text.replace(old, new)
    open(path, 'w').write(text)


edit('docs/DESIGN.md', [
    ("- Hasta que exista el fork, el asistente de primer arranque de Noctalia está apagado: elige paleta y modo por su cuenta, que es cosa del tema del sistema, y es donde se ofrece el ping. Quien cambie el tema desde los ajustes de Noctalia lo deja fuera de sincronía con el resto; con el fork esa página desaparece.",
     "- El asistente de primer arranque de Noctalia está apagado: elige paleta y modo por su cuenta, que es cosa del tema del sistema. Quien cambie el tema desde los ajustes de Noctalia lo deja fuera de sincronía con el resto; esa página desaparece cuando el fork tenga el panel de ajustes propio."),
    ("Lo pediste el 13 de noviembre de 2026, tras verlo en el asistente.",
     "Lo pediste el 13 de noviembre de 2026, tras verlo en el asistente.\n"
     "- **Cómo está hecho.** Desde la fase 3 el shell es `kavat-shell`, en `packages/kavat-shell/`: Noctalia 5.4.1 con la receta de Arch y un parche, `no-ping.patch`, que quita el código que enviaba el ping, su casilla en los ajustes y su tarjeta en el asistente. No queda nada que encender; `tests/theme.py` comprueba que el programa instalado es el fork y que no lleva la dirección del ping. El programa se sigue llamando `noctalia`. Por ahora el fork es ese parche sobre la versión publicada; pasará a un repo aparte cuando lleve los añadidos propios. El diálogo de contraseña de polkit lo dibuja el shell: su agente viene encendido."),
])
edit('README.md', [
    ("what runs today is an installable system with Hyprland and Noctalia as Arch ships them, in this system's colours,",
     "what runs today is an installable system with Hyprland as Arch ships it and a first fork of Noctalia, in this system's colours,"),
    ("Icons, the cursor and the rest of the apps do not follow the theme yet, and `kav` has no full-screen interface yet.",
     "The shell is now `kavat-shell`, a fork of Noctalia whose only change so far is that the anonymous startup ping is gone, code and switches. Icons, the cursor and the rest of the apps do not follow the theme yet, `kav` has no full-screen interface yet and the shell has none of its own panels yet."),
    ("In progress: the theme system, the boot screens, the login screen and `kav` on the command line work |",
     "In progress: the theme system, the boot screens, the login screen, `kav` on the command line and a first fork of the shell work |"),
])
edit('CLAUDE.md', [
    ("el login propios y `kav` en línea de órdenes, y Hyprland y Noctalia van sin modificar;",
     "el login propios y `kav` en línea de órdenes; Hyprland va sin modificar y el shell es `kavat-shell`, Noctalia con un parche que le quita el ping;"),
])
print('done')
