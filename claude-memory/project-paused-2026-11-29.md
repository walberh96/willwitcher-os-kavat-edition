---
name: project-paused-2026-11-29
description: El 29 nov 2026 el usuario formateó el disco del PC de compilación; cómo retomar está en docs/RESUME.md
metadata:
  type: project
---

El 29 de noviembre de 2026 el usuario dio el disco del PC de compilación (CachyOS) a Windows para otro proyecto. El trabajo quedó en pausa en un punto limpio: sexta ISO con 33 pruebas pasando, en el USB Cruzer de 29 GB.

**Why:** necesitaba el disco; quiere retomar el proyecto más adelante.

**How to apply:** al volver, seguir `docs/RESUME.md` en `main`: la rama `build-pc-backup` tiene los scripts de `work/` (all.sh, rest.sh, night5.sh, work/vm/) y estas notas; el release `build-cache-2026-11-29` tiene el paquete de Kavat Chromium (6 h de compilación). `out/`, `vendor/` y los chroots hay que rehacerlos. Ver [[phase-4-plan]] y [[build-host-cachyos-partition]] (esa partición ya no existe).
