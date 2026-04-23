# CLAUDE / CODEX OPERATING MANUAL

## Contexto

Repositorio: App de viajes de naturaleza (experiencias, rutas, eventos, guías) con componentes clave:
- onboarding y pantallas de login/registro
- home con experiencias destacadas
- mapa interactivo
- calendario de eventos
- mensajería básica entre usuarios
- perfil de usuario y gestión de datos personales

Los diseños de referencia son *mobile-first* y se parecerán a:
- pantallas de bienvenida con imágenes a pantalla casi completa
- home con tarjetas de experiencias, puntuaciones y CTA
- navegación inferior con tabs (Inicio, Calendario, Mensajes, Perfil, etc.)

## Principios de trabajo

1. **No fijar el stack de inmediato.**
   - Primero: clarificar requisitos funcionales y no funcionales.
   - Después: proponer 2–3 stacks razonables con argumentos (rendimiento, ecosistema, coste cognitivo, testabilidad).
   - Finalmente: recomendar uno y dejar la decisión explícita en la documentación (`docs/stack-decision.md`).

2. **Todo cambio estructural pasa por un plan.**
   - Antes de crear muchos archivos, generar un plan en texto o un `docs/architecture-plan.md`.
   - Dividir el trabajo en tareas pequeñas que puedan reflejarse en SpecKit (`/speckit.tasks`).

3. **Differences-first.**
   - Siempre que se modifique código existente, mostrar el diff y explicar las razones.

4. **Documentación mínima obligatoria** por cada bloque de trabajo:
   - actualización de `README.md` o docs cuando se añada una funcionalidad visible.
   - comentarios breves en el código solo cuando añadan claridad.

5. **Seguridad y privacidad desde el inicio.**
   - No exponer datos sensibles en logs.
   - Diseñar auth y almacenamiento de datos pensando en uso real (usuarios finales).

## Uso con SpecKit

Cuando trabajes dentro de este repo:

1. Usa SpecKit para gestionar requisitos y planes:
   - `/speckit.constitution` para fijar principios del proyecto.
   - `/speckit.specify` para profundizar en el qué y el por qué del producto.
   - `/speckit.plan` para diseñar la arquitectura, incluyendo decisiones de stack.
   - `/speckit.tasks` para generar un backlog técnico.
   - `/speckit.implement` para ejecutar tareas de forma controlada.

2. No escribas código grande directamente desde el chat general sin antes:
   - tener una tarea concreta en SpecKit
   - o un plan pequeño validado en texto.

## Integración con Serena y otros MCP

- Considera que Serena MCP indexará el código, las specs y estos documentos.
- Escribe commits y documentación pensando en su futura reconsulta semántica.
- Playwright MCP se usará más adelante para pruebas E2E guiadas por agentes.
