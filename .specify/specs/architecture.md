# Architecture

## Vista de alto nivel

```
                                  +--------------------+
                                  |   Cliente móvil    |
                                  |  (Expo / RN Web)   |
                                  +----------+---------+
                                             |
                                       HTTPS / JSON
                                             |
                          +------------------v-------------------+
                          |              API Gateway             |
                          |       (FastAPI, /v1, OpenAPI)        |
                          +------------------+-------------------+
                                             |
            +--------------------+-----------+-----------+--------------------+
            |                    |                       |                    |
   +--------v--------+   +-------v--------+    +---------v--------+  +--------v---------+
   |   Auth service  |   | Experiences /  |    |   Events svc     |  |   Bus interno    |
   |  (argon2, JWT)  |   | Ratings svc    |    |   (calendar)     |  | (eventos dominio)|
   +--------+--------+   +-------+--------+    +---------+--------+  +--------+---------+
            |                    |                       |                    |
            +-----------+--------+-----------+-----------+                    |
                        |                    |                                |
                   +----v---------+    +-----v--------+                +------v--------+
                   |  PostgreSQL  |    |   PostGIS     |               | Recomendador  |
                   |  (relacional)|    |   (geo)       |               | (fase 3, ML)  |
                   +--------------+    +---------------+               +---------------+

                          Observabilidad: logs JSON, /metrics Prometheus
```

## Componentes

### Cliente
- **Expo (React Native)** con **Expo Router** para navegación tipo file-system.
- **React Native Web** para servir la versión web desde el mismo código (mockup actual `web/index.html` se reescribirá como pantallas RN).
- Estado servidor: **TanStack Query** (cache, reintentos, invalidación).
- Mapa: **react-native-maps** en nativo, **MapLibre GL JS** en web.
- Forms y validación: **react-hook-form** + **zod** (schemas compartidos con el backend vía codegen OpenAPI → zod).

### Backend
- **FastAPI (Python 3.12)** sirviendo `/v1`.
- **Pydantic v2** para validación de input/output (alineado con guidelines §6).
- Auth con **Authlib** (OAuth2 futuro) + **argon2-cffi** (hashing actual).
- Capa de servicios separada de routers (testabilidad).
- Migraciones con **Alembic**.

### Datos
- **PostgreSQL 16** con extensión **PostGIS** para datos geográficos (geom, búsqueda por radio, clustering).
- Cada servicio lógico tiene su propio usuario de DB con permisos mínimos (guidelines §3).
- Backups diarios cifrados; retención 30 días en MVP.

### Bus de eventos (interno)
- MVP: tabla `domain_events` con polling, suficiente para volúmenes iniciales.
- Fase 2: migrar a **Redis Streams** o **NATS** si la carga lo justifica.
- Eventos: `experience.published`, `rating.created`, `event.attended`, `user.registered`.

### Recomendador (fase 3)
- Servicio **Python** independiente que consume el bus.
- Solo lectura sobre la DB principal (réplica o vista materializada). Nunca escribe en `users` ni en `auth_*`.

### Observabilidad
- Logs JSON estructurados a stdout, recogidos por el orquestador (Docker / Fly.io / Render — decidir en deploy).
- Métricas Prometheus en `/metrics` (auth interna).
- Traces opcionales con OpenTelemetry en fase 2.

## Despliegue (MVP)

- **Backend + DB**: contenedores Docker. Plataforma candidata: Fly.io o Render (decisión final cuando llegue el momento de deploy).
- **Frontend web**: build estático servido desde CDN (Cloudflare Pages o similar).
- **Frontend móvil**: builds Expo EAS para iOS/Android (fase 2 cuando haya cuenta de dev).
- **Secretos**: gestionados por la plataforma de hosting, nunca en repo. CI los inyecta como env vars.
- **CI**: GitHub Actions — lint, typecheck, tests, build, despliegue a entornos `dev` y `prod`.

## Entornos

- `local` — docker-compose con Postgres+PostGIS, FastAPI en hot reload, Expo en modo dev.
- `dev` — entorno compartido, datos sintéticos, accesible al equipo.
- `prod` — datos reales, acceso restringido, alertas activas.

## Diagrama C4 (a generar)

Pendiente: diagramas C4 (Context, Container, Component) cuando el código exista. Se mantendrán en `docs/diagrams/`.

## Decisiones explícitas

- Stack: ver `docs/stack-decision.md` (decisión razonada con alternativas).
- Auth: ver `docs/security/security_decisions.md` (`SEC-001`).
- Privacidad por defecto restrictiva: `docs/security/security_guidelines.md` §2.

## Trade-offs reconocidos

- Empezar con **monolito modular** (un solo proceso FastAPI con módulos separados) en lugar de microservicios reales. Coste cognitivo bajo, velocidad alta. La separación lógica permite extraer el recomendador y el chat a servicios propios cuando lo necesiten.
- **Bus por tabla** en lugar de broker dedicado: menos infra, suficiente para MVP. Migrar cuando haya >100 eventos/segundo o latencia importe.
- **Expo + RN Web** en lugar de webapp pura + nativo aparte: pierdes ~10-15 % de pulido en cada plataforma a cambio de mantener una sola codebase. Aceptable mientras el equipo sea pequeño.
