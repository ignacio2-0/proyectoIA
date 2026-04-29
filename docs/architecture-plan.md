# Architecture Plan :: travelguia

> Plan operativo: cómo aterrizamos la arquitectura definida en `.specify/specs/architecture.md` en código real, fase a fase. Cada fase entrega valor verificable y deja el repo en estado consistente.

## Fase 0 — Cimientos (semana 1)

Objetivo: repo navegable, CI verde, sin features de producto todavía.

- Estructura monorepo `apps/api`, `apps/mobile`, `packages/schemas`.
- `apps/api`: FastAPI con healthcheck, Dockerfile, Alembic inicializado, sin tablas de negocio.
- `apps/mobile`: Expo en blanco con Expo Router y una pantalla "Hello".
- `docker-compose.yml` con Postgres+PostGIS para desarrollo local.
- GitHub Actions: lint (ruff, eslint), typecheck (mypy, tsc), tests, build.
- README de cada app con instrucciones de arranque local.

**Done cuando:** `docker compose up` arranca DB+API; `npx expo start` arranca el cliente; CI verde en main.

## Fase 1 — Auth + Perfiles (semana 2–3)

- Tablas `users`, `refresh_tokens`, `audit_log`.
- Endpoints: `register`, `login`, `refresh`, `logout`, `me` (GET/PATCH).
- argon2id (`SEC-001`), JWT access+refresh con rotación.
- Rate limiting en `/auth/login` (slowapi o middleware propio).
- Cliente: pantallas onboarding + login + registro + perfil. Tabs inferiores reales.
- Tests de integración con DB real (no mocks).

**Done cuando:** un usuario se registra, inicia sesión, edita su perfil, se desloguea desde móvil y web.

## Fase 2 — Experiencias + Mapa (semana 4–6)

- Tablas `experiences`, `experience_photos`, extensión PostGIS activada.
- Endpoints CRUD de experiencias con visibilidad (`public/approximate/private`, default `private`).
- Endpoint de búsqueda geográfica por radio.
- Cliente: home con tarjetas, detalle de experiencia, vista de mapa con clustering.
- Subida de imágenes (objeto store: S3 compatible — Cloudflare R2 o Backblaze B2).

**Done cuando:** un usuario publica una experiencia con fotos, otro la encuentra en el mapa filtrando por radio.

## Fase 3 — Eventos, Calendario, Valoraciones (semana 7–8)

- Tablas `events`, `event_attendances`, `ratings`.
- Endpoints de calendario y valoraciones.
- Cliente: calendario, detalle de evento, formulario de rating.
- Notificaciones push básicas con Expo Push.

**Done cuando:** un usuario crea un evento, otro se apunta y deja una valoración después.

## Fase 4 — Mensajería (fase 2 del producto)

- Tabla `messages`, endpoints REST + WebSocket para tiempo real.
- Cifrado en reposo a nivel de DB; sin E2E en MVP (decisión a registrar si cambia).
- Cliente: pantalla de mensajes con lista de conversaciones.

## Fase 5 — Recomendador (fase 3 del producto)

- Servicio Python independiente, consume bus de eventos de dominio.
- Modelo inicial baseline (popularidad + filtros del usuario), evoluciona a colaborativo.
- Endpoint `/v1/recommendations` en API gateway que delega al servicio.

---

## Reglas operativas durante la implementación

1. **Una tarea de SpecKit por PR** — ver `.specify/tasks/backlog.md`. PRs pequeños y revisables.
2. **Tests con DB real**, no mocks de Postgres (alineado con guidelines §6 + experiencia general).
3. **Migraciones reversibles** siempre. Si una migración no se puede revertir, se documenta el porqué.
4. **Defaults restrictivos** en columnas de privacidad — guideline §2 es vinculante.
5. **Cada PR de seguridad** trae test de regresión que falla sin el fix (guideline §10).
6. **OpenAPI es la fuente de verdad** del contrato cliente↔servidor. Cliente regenera tipos en cada cambio.
7. **Sin código grande sin tarea SpecKit previa** — CLAUDE.md lo exige.

## Riesgos identificados

| Riesgo                                            | Mitigación                                                            |
|---------------------------------------------------|-----------------------------------------------------------------------|
| RN Web pulido insuficiente                        | Reevaluar en fase 2; tener Next.js como plan B para web               |
| Coste de Expo EAS en builds móviles               | Posponer hasta tener cuenta de dev (fase 2/3 del calendario)          |
| Bus por tabla insuficiente al escalar             | Métricas de latencia en `domain_events`; migrar a NATS si supera SLO  |
| Crecimiento de PostGIS en queries de mapa         | Índices GIST desde la primera migración; explain plans en CI revisado |
| Privacy leaks en respuestas API                   | Schemas Pydantic con `exclude` explícito; tests por endpoint sensible |
