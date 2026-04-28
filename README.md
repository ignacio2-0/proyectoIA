# App de viajes de naturaleza

Aplicación centrada en experiencias de naturaleza (rutas, eventos, guías, localizaciones) con:
- Compartición y valoración de experiencias.
- Visualización en mapa.
- Calendario de eventos.
- En el futuro, recomendaciones personalizadas mediante IA.

Esta app se desarrollará en modo *vibe coding* usando agentes (Claude/Codex) + SpecKit.

## MCP servers

El repo incluye `.mcp.json` con dos servidores que Claude Code arrancará automáticamente al abrir el proyecto (tras aprobarlos la primera vez):

- **Serena** (`uvx`, requiere [uv](https://docs.astral.sh/uv/) instalado) — indexado semántico de código y specs.
- **Playwright** (`npx`, requiere Node.js) — automatización de navegador para pruebas E2E asistidas por agente.
- **travelguia** (server propio, ejercicio didáctico) — FastMCP sobre dominio de la app, ver [`mcp_server/README.md`](mcp_server/README.md).
