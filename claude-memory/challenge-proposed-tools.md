---
name: challenge-proposed-tools
description: "Cuando el usuario propone una herramienta para Willwitcher-OS Kavat Edition, buscar alternativas mejores y recomendarlas con sus pegas, en vez de aceptarla sin más"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 82b777c8-7f26-4f08-95a8-7c995416864c
  modified: 2026-11-14T06:00:47.751Z
---

Dicho por el usuario el 14 de noviembre de 2026, tras cambiar LightDM por greetd: «si en el design yo te propongo usar algo (como lightdm) tú puedes buscar si hay alternativas mejores y recomendármelas». Propuso LightDM porque lleva años usándolo, y no vio la pega de que arrancaba un servidor X solo para el login en un sistema Wayland.

**Why:** sus propuestas vienen a menudo de la costumbre, no de haber comparado. Prefiere que le diga la pega antes de construir, no descubrirla al probar en el PC.

**How to apply:**
- Cuando proponga una pieza (programa, librería, formato), comprobar antes de construir si encaja con el resto del sistema (Wayland, repos de Arch, sin piezas de más) y si hay algo claramente mejor.
- Si lo hay, decírselo con la pega concreta de su propuesta y una recomendación; él decide. Si su propuesta es buena, seguir sin abrir debate.
- Vale también para decisiones ya escritas en `docs/DESIGN.md` que vengan de él: si al implementarlas aparece una pega real, plantearla (como D37 en adelante) en lugar de callar por estar «ya decidido». Esto matiza la regla de no reabrir lo decidido: lo rechazado no se vuelve a preguntar, pero una pega nueva sí se cuenta.
- No convertirlo en preguntas por todo: sigue valiendo «no complicar» ([[english-everywhere-size-no-concern]]).
