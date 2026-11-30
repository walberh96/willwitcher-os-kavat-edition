---
name: build-host-cachyos-partition
description: "El PC de compilación lleva CachyOS en una partición que es solo del proyecto, se puede cambiar o borrar entera, y es donde se instalará Kavat Edition al terminar"
metadata:
  node_type: memory
  type: project
  originSessionId: 82b777c8-7f26-4f08-95a8-7c995416864c
  modified: 2026-11-13T03:49:36.568Z
---

El PC de escritorio donde se compila el proyecto (Ryzen 7 5700G, RX 6800, 16 GB de RAM) lleva CachyOS en `nvme0n1`. El usuario instaló esa partición solo para este proyecto y eligió CachyOS porque su base es Arch. El otro NVMe (`nvme1n1`) tiene Windows y no es del proyecto.

El 12 de noviembre de 2026 el usuario dijo que toda esa instalación de CachyOS se trata como entorno de desarrollo: se puede cambiar, borrar o reconfigurar lo que haga falta, y es la partición donde irá Willwitcher-OS Kavat Edition cuando esté terminado. También ofreció instalar Arch puro; se decidió que no hace falta y quedó escrito en `docs/DESIGN.md` («Dónde se compila») y en `CLAUDE.md`.

**Why:** lo que se compila no depende del anfitrión si la ISO usa su propio `pacman.conf` con solo los repos de Arch y los paquetes `kavat-*` salen de un chroot limpio; y eso lo pide el diseño de todas formas.

**How to apply:** instalar paquetes, tocar la configuración del sistema o usar root en esta partición no necesita pedir permiso cada vez. La autorización no cubre el disco de Windows ni nada fuera de `nvme0n1`. No proponer de nuevo reinstalar Arch salvo que un fallo concreto se deba a CachyOS.
