---
name: phase-4-plan
description: Fase 4 (el agente Kavat) empezó el 19 nov 2026 sobre OpenJarvis; dónde está el plan y qué decisiones esperan revisión
metadata:
  type: project
---

La fase 4 empezó el 19 nov 2026 con la fase 3 todavía abierta (ver [[phase-3-plan]]). El usuario pidió usar el proyecto open source OpenJarvis como base de Kavat.

- El orden del trabajo y el estado están en `agent/PLAN.md` del repo; no duplicarlo aquí.
- Las decisiones D52 a D57 las aprobó el usuario el 19 nov 2026, todas con mi recomendación ("las decisiones están aprobadas con tus recomendaciones"); están en `docs/DESIGN.md`.
- Ollama 0.40.16 con Vulkan está instalado en el PC de compilación (D55), con `pacman -U` desde archive.archlinux.org porque los espejos de CachyOS ya no tenían esa versión; el servicio `ollama` se arranca a mano con `sudo systemctl start ollama` y ve la Radeon RX 6800 (16 GB).
- Mientras un build largo ocupa el chroot (Chromium, unas 6 h), `work/side.sh <carpetas>` compila otros paquetes en una segunda copia del chroot limpio.

- El 19 nov 2026 a las 08:59 el PC se cayó de golpe mientras corría el test del modelo (`agent/bench/run.py`) sobre Vulkan; causa desconocida. Desde entonces el test se corre un modelo cada vez, en `out/agent-bench/alone/<modelo>/`, y se hace commit y `sync` antes de trabajos largos.
- El usuario dijo ese día que siga con todo lo que quede de la fase 4 tomando yo las decisiones recomendadas, y que las revisa al final. Desde el 28 nov 2026 esas decisiones se anotan como R1, R2… en `docs/PROGRESS.md` (la página que lee en el móvil), que se actualiza, se confirma y se sube tras cada paso; ese día autorizó también hacer push y compilar sin esperar su aprobación.
- Nada en la tarjeta gráfica (Ollama con Vulkan) mientras trabajo sin el usuario: tiró el PC dos veces (P1 en `docs/PROGRESS.md`). El test del modelo se corre con `agent/bench/run.py --cpu`.
- El estado del trabajo está en `docs/PROGRESS.md` y `agent/PLAN.md`, no aquí.

**Why:** el usuario delega decisiones cuando trabajo desatendido y las revisa después.
**How to apply:** al retomar la fase 4, leer `docs/PROGRESS.md` y `agent/PLAN.md`; las decisiones que tome solo van a `docs/PROGRESS.md` como R-siguiente.

- Aprendido el 28 nov 2026 al probar: `tests/*.py` se leen cuando cada prueba empieza, así que una comprobación nueva de algo que la ISO en prueba no trae la hace fallar; meter todo en `out/repo` **antes** de lanzar `work/night5.sh` y no tocar `tests/` ni `out/repo` mientras se construye la ISO (unos 3 min; la batería entera, unos 100). Un esperador con `pgrep -f palabra` se ve a sí mismo: usar `pgrep -x` o `[p]alabra`.
