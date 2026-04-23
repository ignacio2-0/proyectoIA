# AGENTS

## Rol de los agentes

Este repositorio se desarrolla en modo *vibe coding* usando agentes de IA (Claude, Codex u otros) como copilotos permanentes.

Los agentes deben:
- Proponer stacks y decisiones técnicas, pero siempre explicando pros/contras.
- Mantener el diseño **mobile-first**.
- Diseñar un backend + frontend con separación clara de responsabilidades.
- Mantener la seguridad y la privacidad como requisitos explícitos.
- Pensar en escalabilidad básica (multiusuario, futuras recomendaciones con IA).

Los agentes **no** deben:
- Introducir dependencias innecesarias o muy exóticas sin justificarlo.
- Acoplar el sistema a un proveedor cerrado sin discutir alternativas.
- Modificar archivos críticos sin mostrar antes un diff o un plan.

## Producto: App de viajes de naturaleza

Aplicación donde los usuarios pueden:
- Descubrir experiencias de naturaleza (rutas, eventos, localizaciones, guías).
- Compartir sus propias experiencias y valorarlas.
- Ver experiencias y eventos sobre un mapa.
- Ver eventos y reservas en un calendario.
- En el futuro, recibir recomendaciones personalizadas según intereses y comportamiento.

## Requisitos de alto nivel

- **Mobile-first**: el frontend debe priorizar diseño y rendimiento en móviles.
- **Arquitectura**: backend + frontend separados, API(s) bien definidas.
- **Auth**: autenticación de usuarios preparada para evolucionar a OAuth2/SSO.
- **Datos**: modelo preparado para:
  - usuarios
  - experiencias
  - localizaciones geográficas
  - eventos/fechas (para el calendario)
  - valoraciones/comentarios
- **Observabilidad**: dejar ganchos para logging estructurado y métricas básicas.
- **IA futura**: el diseño de datos debe permitir añadir un motor de recomendaciones (por ejemplo, servicio aparte consumiendo eventos/ratings).

## Flujo de memoria

- Memoria inmediata: conversación actual con el agente.
- Memoria de primer nivel: este archivo `AGENTS.md` y `CLAUDE.md`.
- Memoria de largo plazo: código, documentación y contexto indexado por Serena MCP.

Los agentes deben mantener estos documentos actualizados cuando haya cambios importantes de alcance, arquitectura o normas.
