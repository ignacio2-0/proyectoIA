# Backlog Técnico

> Generado a partir de `architecture.md` y `architecture-plan.md`. Cada tarea es la unidad de un PR. IDs estables (`T-NNN`) — no se reutilizan tras completar.

Estado: `todo` | `doing` | `done` | `blocked`.

---

## Fase 0 — Cimientos

- **T-001** `todo` — Crear estructura monorepo `apps/api`, `apps/mobile`, `packages/schemas` con READMEs vacíos por app.
- **T-002** `todo` — `apps/api`: scaffold FastAPI con `/health`, `pyproject.toml`, ruff + mypy + pytest configurados.
- **T-003** `todo` — `apps/api`: Dockerfile multi-stage, `docker-compose.yml` con Postgres 16 + PostGIS.
- **T-004** `todo` — `apps/api`: Alembic inicializado, primera migración vacía, comando documentado.
- **T-005** `todo` — `apps/mobile`: scaffold Expo + Expo Router con pantalla "Hello" y eslint+tsc.
- **T-006** `todo` — `packages/schemas`: pipeline OpenAPI → tipos TS/zod (script `pnpm gen`).
- **T-007** `todo` — GitHub Actions: workflow de lint/typecheck/test para Python y TS por separado.
- **T-008** `todo` — README raíz: instrucciones de arranque local end-to-end.

## Fase 1 — Auth + Perfiles

- **T-101** `todo` — Migración: tabla `users` con `password_hash` nullable, `privacy_settings` JSONB con default `{}`.
- **T-102** `todo` — Migración: tabla `refresh_tokens` con índice por `user_id` y `expires_at`.
- **T-103** `todo` — Migración: tabla `audit_log` (append-only, sin updates permitidos por permisos de DB).
- **T-104** `todo` — `auth/register`: validación pydantic, hashing argon2id, audit log entry.
- **T-105** `todo` — `auth/login`: emisión JWT access (15 min) + refresh (30 d), rotación.
- **T-106** `todo` — `auth/refresh` y `auth/logout` con revocación server-side.
- **T-107** `todo` — Rate limiting en `/auth/login` (10/min/IP) con tests de regresión.
- **T-108** `todo` — Endpoints `me` GET/PATCH con respuesta filtrada (sin email a terceros).
- **T-109** `todo` — Cliente: pantallas onboarding, login, registro, recuperar contraseña.
- **T-110** `todo` — Cliente: pantalla de perfil, edición, logout. Persistir tokens en SecureStore (móvil) / cookies httpOnly (web).
- **T-111** `todo` — Tests E2E con Playwright MCP: flujo registro → login → editar perfil → logout.

## Fase 2 — Experiencias + Mapa

- **T-201** `todo` — Migración: extensión PostGIS, tablas `experiences`, `experience_photos` con índice GIST.
- **T-202** `todo` — Endpoints CRUD de experiencias con `location_visibility` default `private`.
- **T-203** `todo` — Endpoint `experiences/search/geo` con paginación cursor-based.
- **T-204** `todo` — Subida de fotos a object store S3-compatible; URLs firmadas para lectura.
- **T-205** `todo` — Cliente: home con tarjetas + filtros básicos (tipo, dificultad).
- **T-206** `todo` — Cliente: detalle de experiencia con galería de fotos.
- **T-207** `todo` — Cliente: vista de mapa con clustering (react-native-maps + MapLibre web).
- **T-208** `todo` — Tests de privacidad: experiencia `private` no aparece a terceros, `approximate` ofusca coordenadas.

## Fase 3 — Eventos + Calendario + Valoraciones

- **T-301** `todo` — Migración: tablas `events`, `event_attendances`, `ratings`.
- **T-302** `todo` — Endpoints de eventos y asistencias.
- **T-303** `todo` — Endpoint `/events/upcoming` con filtros.
- **T-304** `todo` — Endpoint `/experiences/{id}/ratings` con regla "1 rating por usuario por experiencia".
- **T-305** `todo` — Cliente: pantalla de calendario.
- **T-306** `todo` — Cliente: formulario de valoración + visualización en detalle.
- **T-307** `todo` — Notificaciones push: registro de device token + envío vía Expo Push.

## Fase 4 — Mensajería (fase 2 del producto)

- **T-401** `todo` — Migración tabla `messages` con índices por conversación.
- **T-402** `todo` — Endpoints REST + WebSocket de chat 1:1.
- **T-403** `todo` — Cliente: lista de conversaciones + pantalla de chat.
- **T-404** `todo` — Decisión y registro en `security_decisions.md` sobre cifrado de mensajes.

## Fase 5 — Recomendador (fase 3 del producto)

- **T-501** `todo` — Tabla `domain_events` + publishers en endpoints relevantes.
- **T-502** `todo` — Servicio recomendador (Python) consumiendo el bus.
- **T-503** `todo` — Endpoint `/v1/recommendations` que delega al servicio.
- **T-504** `todo` — Modelo baseline (popularidad + intereses del usuario).

---

## Cómo trabajar este backlog

1. Mover una tarea a `doing` al empezar (1 sola en `doing` por persona).
2. Un PR por tarea. Título del PR `T-NNN: <titulo>`.
3. Marcar `done` solo cuando el PR esté mergeado a `main`.
4. Tareas nuevas se añaden al final de su fase con el siguiente ID correlativo.
5. Si una tarea se descompone en sub-tareas, las sub-tareas reciben IDs propios y la tarea original queda como "epic" referenciándolas.
