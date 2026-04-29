# Product Specification

## Overview
App de viajes de naturaleza centrada en experiencias auténticas, con componentes clave:
- Descubrimiento de experiencias (rutas, eventos, guías, localizaciones)
- Compartición y valoración comunitaria
- Visualización en mapa interactivo
- Calendario de eventos
- Comunicación entre usuarios
- Perfil de usuario y gestión de datos personales

## Key Features (MVP)
1. **Authentication & Profiles**
   - Registro e inicio de sesión (email + password, argon2id — ver `SEC-001`)
   - Recuperación de contraseña por email
   - Gestión de perfil de usuario (avatar, bio, intereses, privacidad)
   - Listado de experiencias publicadas por el usuario

2. **Experience Discovery**
   - Listado de experiencias con filtros (tipo, ubicación, dificultad, duración)
   - Detalle de experiencia con fotos, descripción, ubicación, reseñas
   - Sistema de valoración (1–5 estrellas + comentario)
   - Búsqueda full-text por título y descripción

3. **Map Integration**
   - Vista de experiencias en mapa
   - Marcadores agrupados (clustering) por densidad
   - Búsqueda geográfica (radio desde un punto)
   - Localización privada por defecto (opt-in para compartir)

4. **Calendar**
   - Vista de eventos próximos del usuario
   - Filtros por tipo de experiencia
   - Recordatorios (push notifications)

5. **Messaging** (Fase 2)
   - Chat 1:1 entre usuarios
   - Contacto con guías de experiencia

6. **Future: AI Recommendations** (Fase 3)
   - Recomendaciones personalizadas basadas en historial e intereses
   - Scoring de compatibilidad usuario-experiencia
   - Servicio independiente que consume eventos/ratings (no toca tablas de auth — ver guidelines §3)

---

## Non-Functional Requirements

### Performance
- **First Contentful Paint** móvil < 2 s en 4G simulada.
- **Time to Interactive** < 3.5 s en gama media (Pixel 4a equivalente).
- API p95 < 300 ms en endpoints de lectura, < 800 ms en escritura.
- Lista de experiencias paginada (cursor-based), 20 elementos por página.

### Disponibilidad
- Objetivo MVP: 99.0 % mensual (no SLA contractual).
- Errores 5xx alertados a partir de 1 % de requests en ventana de 5 min.

### Accesibilidad
- WCAG 2.1 AA en pantallas críticas (login, registro, detalle de experiencia, perfil).
- Contraste mínimo 4.5:1, navegación por teclado en versión web, soporte de lectores de pantalla.
- Tipografía mínima 14 px, targets táctiles ≥ 44×44 px.

### Internacionalización
- MVP en español. Estructura preparada (claves i18n) para añadir inglés sin refactor.
- Fechas y números formateados según locale del dispositivo.

### Offline / red intermitente
- Las pantallas ya cargadas se mantienen visibles sin conexión (cache-first en GET).
- Acciones de escritura encoladas y reintentadas (mensajes, valoraciones) cuando la red vuelve.
- No se asume offline-first completo en el MVP.

### Privacidad y seguridad
- Ver `docs/security/security_guidelines.md` — principios vinculantes.
- Datos sensibles cifrados en reposo (DB) y en tránsito (TLS 1.2+).
- No se loguean emails, tokens, ni coordenadas exactas en producción.
- Ubicación en tiempo real es **opt-in explícito** y revocable en cualquier momento.

### Observabilidad
- Logging estructurado JSON con `request_id` propagado entre servicios.
- Métricas RED (Rate, Errors, Duration) por endpoint vía Prometheus o equivalente.
- Tracing distribuido opcional fase 2 (OpenTelemetry).

### Escalabilidad básica
- Arquitectura stateless en backend (sesiones en JWT, no en memoria).
- DB con índices en campos de búsqueda (geo, tags, fecha).
- Recomendador como servicio aparte para no acoplar al monolito MVP.

---

## Modelo de datos (alto nivel)

Entidades núcleo y relaciones. Detalles de columnas, constraints e índices van en migraciones SQL.

- **users** — `id`, `email` (unique), `password_hash` (nullable, OAuth2 futuro), `display_name`, `avatar_url`, `bio`, `created_at`, `privacy_settings` (JSON, defaults restrictivos).
- **experiences** — `id`, `author_user_id` → users, `title`, `description`, `type` (enum: ruta, evento, guía, localización), `difficulty`, `duration_minutes`, `geom` (PostGIS POINT), `location_visibility` (enum: public, approximate, private), `published`, `created_at`.
- **experience_photos** — `id`, `experience_id`, `url`, `position`.
- **events** — `id`, `experience_id` → experiences, `start_at`, `end_at`, `capacity`, `meeting_point` (geom).
- **event_attendances** — `event_id`, `user_id`, `status` (enum: registered, attended, cancelled).
- **ratings** — `id`, `experience_id`, `author_user_id`, `stars` (1–5), `comment`, `created_at`.
- **messages** (fase 2) — `id`, `sender_id`, `recipient_id`, `body`, `sent_at`, `read_at`.
- **audit_log** — `id`, `actor_user_id`, `action`, `target_type`, `target_id`, `at`, `request_id`.

Reglas de privacidad sobre el modelo:
- `privacy_settings` con defaults `false` (guidelines §2).
- `location_visibility = private` por defecto en experiencias nuevas.
- `users.email` nunca se devuelve en responses de otros usuarios.

---

## API Contracts (esqueleto MVP)

REST + JSON, versionada en `/v1`. OpenAPI generado desde el backend.

| Método | Path                                    | Auth | Descripción                          |
|--------|-----------------------------------------|------|--------------------------------------|
| POST   | `/v1/auth/register`                     | —    | Registro email + password            |
| POST   | `/v1/auth/login`                        | —    | Devuelve JWT access + refresh        |
| POST   | `/v1/auth/refresh`                      | refresh | Renueva access token              |
| POST   | `/v1/auth/logout`                       | yes  | Invalida refresh token               |
| GET    | `/v1/me`                                | yes  | Perfil del usuario actual            |
| PATCH  | `/v1/me`                                | yes  | Actualiza perfil / privacidad        |
| GET    | `/v1/experiences`                       | opt  | Lista paginada con filtros           |
| GET    | `/v1/experiences/{id}`                  | opt  | Detalle de experiencia               |
| POST   | `/v1/experiences`                       | yes  | Crea experiencia                     |
| PATCH  | `/v1/experiences/{id}`                  | yes  | Edita experiencia (autor)            |
| GET    | `/v1/experiences/search/geo`            | opt  | Búsqueda por radio (lat,lng,r)       |
| POST   | `/v1/experiences/{id}/ratings`          | yes  | Crea valoración                      |
| GET    | `/v1/events/upcoming`                   | yes  | Calendario del usuario               |
| POST   | `/v1/events/{id}/attend`                | yes  | Registrar asistencia                 |

Errores: formato RFC 7807 (`application/problem+json`).
Rate limiting: `/auth/login` 10/min/IP, escrituras 60/min/usuario, lecturas 600/min/usuario.

---

## Auth strategy

- MVP: email + password, hash argon2id (`SEC-001`).
- Tokens: JWT access (15 min) + refresh (30 días, rotación, almacenado server-side para revocación).
- Diseño preparado para añadir OAuth2 (Google/Apple) sin migrar usuarios existentes — `password_hash` nullable.
- Recuperación de contraseña vía email con token de un solo uso, expira en 30 min.

---

## Observability hooks

- Backend emite logs JSON con `request_id`, `user_id` (cuando aplica), `route`, `status`, `duration_ms`.
- Eventos de dominio (`experience.published`, `rating.created`, `event.attended`) emitidos a un bus interno; el recomendador futuro los consumirá sin acoplarse a la DB principal.
- Métricas expuestas en `/metrics` (formato Prometheus) detrás de auth interna.
