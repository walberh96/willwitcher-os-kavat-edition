---
name: phase-2-plan
description: "(CERRADA) Plan y estado de la fase 2 (instalador) de Willwitcher-OS Kavat Edition; el usuario pidió terminarla de forma autónoma, avisarle al final y dejar todo en git"
metadata:
  node_type: memory
  type: project
  originSessionId: 82b777c8-7f26-4f08-95a8-7c995416864c
  modified: 2026-11-13T14:10:48.459Z
---

El 13 de noviembre de 2026 el usuario dio la fase 1 por cerrada y pidió seguir con la fase 2 sin parar: «cuando termines esta fase me avisas y haz commit actualizando todo». Quiere pocas interrupciones; se le avisa al terminar. El push sigue sin estar incluido.

Decisiones del 13 de noviembre de 2026:
- D33: cifrado con GRUB y TPM2, apagado por defecto («no es algo que vaya a utilizar, me da igual»). Hecho con el paso propio `installer/luks-keys` y `00_kavat-unlock` en kavat-boot.
- D34: Secure Boot quitado del todo (sin shim, sin sbctl ni firmas): el usuario siempre lo apaga y no quiere piezas del AUR que puedan ser una vulnerabilidad.
- Puerta en hardware real: permiso total sobre el USB `sda`; instalar al lado de CachyOS, «lo que te sea más cómodo».

Preparado para la puerta (13 nov 2026): CachyOS encogido a 231 GiB (nvme0n1p2); nvme0n1p3 (230.8 GiB, Btrfs, etiqueta KAVAT, nombre GPT kavat) vacía para «Replace a partition»; la partición EFI nvme0n1p1 de CachyOS (Limine, 4 GiB) se comparte. Tabla anterior guardada en `~/nvme0n1-before-kavat.sfdisk`. ISO del commit 523a757 escrita y verificada en el USB `sda`. Ensayado en VM (`out/test/replace/`): BOOTX64.EFI ajeno intacto. Placa ASUS ROG STRIX B550-F: menú de arranque con F8. Para volver a CachyOS: entrada Limine (Boot0002).

**Fase 2 cerrada el 13 nov 2026**: instalada en hardware real (nvme, junto a CachyOS), snapshot arrancado y rollback hechos por el usuario. Arreglos que solo salieron en hardware real: la sesión en vivo espera a udev antes de Hyprland (amdgpu tardaba), y unpackfs copia desde /run/archiso/airootfs porque con RAM de sobra archiso hace copytoram y desmonta el USB. Ojo: los nombres nvme0n1/nvme1n1 se intercambian entre arranques; identificar discos por tamaño o contenido, nunca por nombre. Quedan para la fase 3: ventana de Calamares oscurecida tras elegir partición, «splash splash» duplicado en la línea del kernel (grubcfg kernel_params + Calamares lo añade), y el usuario quiere quitar el «Anonymous Startup Ping» en el fork de Noctalia.

Estado de los pasos: instalación básica, base (zram, linux-lts, GRUB limpio), snapshots arrancables, modo seguro y Plymouth hechos y probados en VM. Cifrado hecho (`tests/install.py --encrypt`, con swtpm). Falta la puerta: instalación en hardware real y vuelta atrás desde un snapshot.

**Why:** la puerta de la fase 2 y sus supuestos por comprobar están al final de `docs/DESIGN.md`.

**How to apply:** mirar `git log` y el README para ver por dónde va; no dar la fase por cerrada sin la instalación en hardware real ([[build-host-cachyos-partition]]). Las compilaciones y pruebas largas se lanzan con `systemd-inhibit --what=sleep:idle` porque el PC se suspende solo, y un mensaje del usuario corta el comando que esté esperando: comprobar qué quedó en marcha y seguir. Lecciones: start-hyprland relanza Hyprland con `--safe-mode` tras un cuelgue, y Hyprland busca en `~/.config/hypr` aunque `XDG_CONFIG_HOME` apunte a otra carpeta; una prueba que apaga la máquina justo tras iniciar sesión deja el siguiente arranque en modo seguro. Calamares busca systemd con `which` (sin él, initramfs clásico); Calamares ignora los `defaults` de grubcfg si no se pone `always_use_defaults: true`; `configfile` de grub-btrfs rompe las rutas de `grub-reboot`, por eso existe `kavat-boot-once`. GRUB prueba las llaves LUKS2 en el orden del JSON (orden de inserción), por eso luks-keys quita y vuelve a poner la contraseña. En Calamares, Alt+C solo enfoca «Encrypt system» porque Cancel comparte la letra.
