# Stack Decision :: travelguia

> Documento vivo. Cualquier cambio de stack mayor exige una nueva entrada y deja la anterior visible.

## Contexto

App de viajes de naturaleza, mobile-first, con web acompañante. Requisitos guía:
- Móvil nativo (iOS + Android) y web — ambos en hoja de ruta.
- Mapa con búsqueda geográfica y clustering.
- Backend con auth, datos relacionales, datos geográficos y un recomendador futuro.
- Equipo pequeño (asumimos 1–3 devs durante el MVP). Coste cognitivo importa.
- Ya existe `mcp_server/` en Python (FastMCP) — el ecosistema Python está presente.

## Alternativas evaluadas

### Opción A — Expo (RN + RN Web) + FastAPI + PostgreSQL/PostGIS  ✅ **Elegida**

**Pros**
- Una sola codebase para móvil (iOS+Android) y web. Reduce duplicación.
- FastAPI alinea con el ecosistema Python ya en uso (mcp_server, futuro recomendador con scikit-learn / pandas).
- Pydantic v2 cubre el principio "validar todo lo que cruza red" (guidelines §6).
- OpenAPI auto-generado → tipos TS en cliente vía codegen.
- Authlib + argon2-cffi cubren `SEC-001` y dejan OAuth2 listo para el futuro.

**Contras**
- RN Web no iguala el pulido de un Next.js puro en web. Pérdida estimada 10–15 %.
- Dos lenguajes (TS cliente + Python backend) — más superficie cognitiva que un full-stack TS.
- Build móvil requiere Expo EAS (cuenta y créditos) cuando llegue el momento.

### Opción B — Next.js (App Router) + Capacitor + NestJS + PostgreSQL/PostGIS

**Pros**
- TypeScript end-to-end, una sola lengua. Tipos compartidos triviales.
- Next.js da SEO y SSR de serie — útil si la web se quiere indexable.
- Ecosistema enorme, gran cantidad de ejemplos.

**Contras**
- Capacitor envuelve la web en webview: rendimiento y ergonomía móvil inferiores a RN nativo.
- NestJS añade verbosidad (decoradores, módulos) sin beneficio claro a escala MVP.
- Recomendador futuro probablemente Python igualmente — terminamos con dos backends.
- No aprovecha el ecosistema Python ya presente.

### Opción C — SvelteKit + FastAPI + PostgreSQL/PostGIS (PWA, sin móvil nativo)

**Pros**
- Stack más liviano y rápido de aprender. Bundles pequeños.
- PWA cubre buena parte del caso móvil sin app stores.

**Contras**
- Sin app nativa real: notificaciones push limitadas en iOS, sin acceso fluido a sensores/cámara/mapa offline.
- Comunidad mucho menor → menos librerías de mapas/calendarios listas.
- No cubre el requisito explícito "web y móvil" del constitution.

## Decisión

**Opción A — Expo + FastAPI + PostgreSQL/PostGIS.**

Razones decisivas:
1. Cubre móvil nativo y web sin duplicar código de pantallas.
2. Aprovecha la inversión Python ya hecha (mcp_server, recomendador futuro).
3. Pydantic + OpenAPI hacen cumplir guidelines §6 (validación) sin esfuerzo extra.
4. Curva de aprendizaje aceptable para un equipo pequeño, sin atarnos a un cloud propietario.

## Consecuencias

- El mockup actual `web/index.html` se reescribirá como pantallas Expo Router (no se mantiene HTML estático).
- Estructura de repo objetivo:
  ```
  travelguia/
    apps/
      mobile/        # Expo (RN + RN Web)
      api/           # FastAPI
    packages/
      schemas/       # OpenAPI → TS/zod codegen
    mcp_server/      # se mantiene como ejercicio didáctico
    docs/, .specify/
  ```
- CI debe correr lint+test para Python y TS por separado.
- Onboarding documentado en `apps/mobile/README.md` y `apps/api/README.md` cuando se creen.

## Reversibilidad

Decisión revisable si:
- El recomendador futuro **no** termina siendo Python.
- RN Web bloquea casos de uso reales (probaríamos Next.js en web y mantendríamos Expo solo en móvil).
- El equipo crece con perfiles full-stack TS y la dualidad de lenguajes pesa.

Cualquier cambio se documenta como **STACK-002** dejando esta entrada visible.
