# travelguia MCP server (ejercicio)

Server FastMCP didáctico sobre el dominio de la app. **No es producción**: catálogo mock en memoria, sin auth, sin DB, sin red.

## Componentes

| Tipo | Nombre | Descripción |
|---|---|---|
| Tool | `buscar_experiencias(zona?, dificultad?)` | Filtra el catálogo. |
| Tool | `recomendar_ruta(perfil)` | Razona sobre el catálogo usando *sampling* (el LLM lo pone el cliente). |
| Resource | `experiencias://catalogo` | Catálogo completo (read-only). |
| Prompt | `plan_viaje(destino, dias)` | Mensaje inicial de planificación. |

## Requisitos

- [uv](https://docs.astral.sh/uv/) instalado.
- Python ≥ 3.10 (uv lo gestiona).

## Modo desarrollo (con MCP Inspector)

```bash
cd mcp_server
uv run fastmcp dev server.py
```

Esto arranca el server con hot reload + abre el MCP Inspector en el navegador para probar tools, resources y prompts manualmente.

## Modo Claude Code

Está registrado en el `.mcp.json` de la raíz del repo como `travelguia`. Al abrir Claude Code en el proyecto te pedirá aprobarlo la primera vez. Internamente lanza:

```
uv run --directory ./mcp_server server.py
```

## Limitaciones conscientes

- Datos hardcodeados en `server.py` (`CATALOGO`).
- Sin tests.
- Transporte stdio (no HTTP).
- `recomendar_ruta` requiere un cliente que soporte *sampling* (Claude Code lo soporta; otros clientes pueden no).
