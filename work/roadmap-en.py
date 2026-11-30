p = 'docs/img/roadmap.html'
s = open(p).read()
pairs = [
    ('<h1>Cada fase termina en algo que arranca y se puede probar</h1>', '<h1>Every phase ends in something that boots and can be tried</h1>'),
    ('<b>Fase 0 · Diseño</b><span>Este documento cerrado: base, instalador, temas, gestor de paquetes y agente decididos.</span>',
     '<b>Phase 0 · Design</b><span>This document closed: base, installer, themes, package manager and agent decided.</span>'),
    ('Puerta: decisiones abiertas respondidas', 'Gate: the open decisions answered'),
    ('<b>Fase 1 · ISO que arranca</b><span>Perfil de archiso, repo [kavat] y sesión en vivo con Hyprland y Noctalia sin modificar.</span>',
     '<b>Phase 1 · An ISO that boots</b><span>archiso profile, the [kavat] repository and a live session with Hyprland and Noctalia unmodified.</span>'),
    ('Puerta: la ISO arranca en una máquina virtual hasta el escritorio', 'Gate: the ISO boots in a virtual machine all the way to the desktop'),
    ('<b>Fase 2 · Instalador</b><span>Calamares instala a disco con Btrfs, snapshots arrancables, cifrado opcional y LightDM.</span>',
     '<b>Phase 2 · Installer</b><span>Calamares installs to disk with Btrfs, bootable snapshots, optional encryption and LightDM.</span>'),
    ('Puerta: instalación limpia en hardware real y vuelta atrás desde un snapshot', 'Gate: a clean installation on real hardware, and going back from a snapshot'),
    ('<b>Fase 3 · Identidad (ahora)</b><span>Sistema de temas, greeter propio, fork de Noctalia y kav con la allowlist de AUR.</span>',
     '<b>Phase 3 · Identity (now)</b><span>Theme system, the system\'s own greeter, a fork of Noctalia and kav with the AUR allowlist.</span>'),
    ('Puerta: el tema cambia en vivo y kav rechaza un paquete fuera de la lista', 'Gate: the theme changes live and kav refuses a package outside the list'),
    ('<b>Fase 4 · Agente</b><span>kavatd con herramientas y permisos, modelo elegido por pruebas, panel en el shell y voz opcional.</span>',
     '<b>Phase 4 · Agent</b><span>kavatd with tools and permissions, a model chosen by tests, a panel in the shell and optional voice.</span>'),
]
for old, new in pairs:
    assert s.count(old) == 1, old[:50]
    s = s.replace(old, new)
open(p, 'w').write(s)
