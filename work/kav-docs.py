"""Puts kav in the documents: run once, after the commit of the boot and the login."""
p = 'docs/DESIGN.md'
s = open(p).read()


def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:70])
    s = s.replace(old, new)


rep('commit   = "3f9c2ab"          # commit del PKGBUILD revisado',
    'commit   = "3f9c2ab41d0e5f6a7b8c9d0e1f2a3b4c5d6e7f80"   # commit del PKGBUILD revisado, entero')
rep('''**Interfaz de terminal.** `kav` sin argumentos abre una TUI de pantalla completa.''',
    '''**Cómo está hecho.** Desde la fase 3, y probado en máquina virtual con `tests/kav.py`:

- **`kav`** es un programa en Rust, en `kav/`, de un solo binario. Corre como tu usuario y pide root con `sudo` solo para lo que lo necesita: pacman, y escribir una aprobación.
- **De dónde sale un paquete**: primero se mira en los repos de pacman, y solo si no está ahí, en la lista revisada. Así un paquete del AUR nunca suplanta a uno de Arch. Si uno de los paquetes pedidos se rechaza, no se instala ninguno.
- **La lista revisada** son dos archivos con la misma forma: `/usr/share/kav/allowlist.toml`, que viene con el sistema, y `/etc/kav/allowlist.toml`, con lo aprobado en esta máquina, que manda. La que viene con el sistema está vacía: ningún paquete del AUR entra sin que una persona lo haya leído.
- **El commit va entero**, con sus cuarenta caracteres: una forma corta la puede igualar otro commit hecho a propósito.
- **`kav review <paquete>`** baja el repositorio del paquete en el AUR y lo enseña: entero la primera vez, y después solo lo que cambió desde el commit aprobado. Marca las líneas que merecen una segunda mirada, como descargar algo y ejecutarlo, pedir root, tocar tu carpeta personal, saltarse una suma de comprobación o traer un script de instalación, y dice de qué dominios descarga y cuáles son nuevos. Aprobar es teclear el nombre del paquete; la aprobación la escribe root.
- **Compilar** un paquete aprobado es dejar su carpeta exactamente en el commit aprobado, compilarlo con las herramientas de Arch en un sistema limpio que no ve tu carpeta personal, e instalar el resultado con pacman. Si el AUR no tiene ese commit, no se compila nada. Esas herramientas, `devtools`, arrastran mucho y no vienen instaladas: `kav` las instala la primera vez que hacen falta.
- **`kav update`** actualiza el sistema con pacman y recompila los paquetes del AUR cuyo commit aprobado cambió. Uno instalado que ya no está en la lista se queda como está.
- **`kav undo`** vuelve al snapshot que quedó antes del último cambio de paquetes, y dice cuál fue ese cambio. Usa `kavat-rollback`, así que hay que reiniciar.
- **`kav request`** apunta un paquete como pedido; `kav list --aur` enseña la lista, lo instalado y lo pedido.
- **`kav doctor`** mira servicios fallidos, paquetes huérfanos, archivos `.pacnew` y `.pacsave`, espacio en disco, que los snapshots se sigan tomando y que la base de datos de pacman no quedó bloqueada.
- **Recién instalado**, pacman aún no tiene sus listas de paquetes, y `kav` lo dice en vez de dar un paquete por inexistente: `kav update` las baja.
- **Queda para más adelante en esta fase**: la TUI, la firma de la lista, que un paquete del AUR dependa de otro del AUR, las noticias de Arch con sus intervenciones guiadas, las migraciones, las guardas de transacción y el firmware. Compilar de verdad un paquete del AUR necesita red, y la máquina de pruebas no tiene: la prueba llega hasta comprobar qué commit se compilaría.

**Interfaz de terminal.** `kav` sin argumentos abre una TUI de pantalla completa.''')
open(p, 'w').write(s)

p = 'README.md'
s = open(p).read()
rep("the theme system in `themes/`, the login screen in `greeter/` and the tests in `tests/`.",
    "the theme system in `themes/`, the login screen in `greeter/`, the package manager in `kav/` and the tests in `tests/`.")
rep("Icons, the cursor and the rest of the apps do not follow the theme yet.",
    "`kav` is the one command over pacman: it installs from Arch's repositories and refuses any AUR package that is not on the reviewed list, which starts empty; `kav review` shows a package with its risky lines marked, and an approved package is built from the exact commit that was read. Icons, the cursor and the rest of the apps do not follow the theme yet, and `kav` has no full-screen interface yet.")
rep("tests/startup.py      # watches the boot menu, the loading screen and the login for the theme, and boots the recovery console\n",
    "tests/startup.py      # watches the boot menu, the loading screen and the login for the theme, and boots the recovery console\ntests/kav.py          # asks kav for packages on and off the reviewed list, and undoes a change\n")
rep("In progress: the theme system, the boot screens and the login screen work |",
    "In progress: the theme system, the boot screens, the login screen and `kav` on the command line work |")
open(p, 'w').write(s)

p = 'CLAUDE.md'
s = open(p).read()
rep("ya existen el sistema de temas, `kavat-theme`, el menú de arranque, la pantalla de carga y el login propios, y Hyprland y Noctalia van sin modificar;",
    "ya existen el sistema de temas, `kavat-theme`, el menú de arranque, la pantalla de carga y el login propios y `kav` en línea de órdenes, y Hyprland y Noctalia van sin modificar;")
rep("Lo que comparten las pruebas está en `tests/machine.py`. Las cuatro últimas trabajan sobre una capa encima del disco instalado, así que no lo cambian.",
    "- `tests/kav.py [--encrypted]`: sobre el mismo disco, pide a `kav` paquetes de dentro y de fuera de la lista revisada, con una carpeta que hace de AUR, y deshace un cambio con `kav undo`. Es la otra media puerta de la fase 3. Usa las listas de paquetes que `tools/build-repo.sh` deja en su chroot.\n\nLo que comparten las pruebas está en `tests/machine.py`. Las cinco últimas trabajan sobre una capa encima del disco instalado, así que no lo cambian.")
rep("`kavat-greeter`, el login, está en `greeter/`:",
    "`kav` está en `kav/` y también es Rust, con su código en `kav/core/`; sus pruebas unitarias se pasan con `cargo test` dentro de esa carpeta. No se prueba `kav install` en el PC de compilación: allí los repos de CachyOS tienen paquetes, como `yay`, que en Kavat no existen.\n\n`kavat-greeter`, el login, está en `greeter/`:")
open(p, 'w').write(s)
print('done')
