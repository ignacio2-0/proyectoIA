"""Travelguia MCP server — ejercicio.

Modos de ejecucion:
    python server.py            # stdio (default, usado por Claude Code via .mcp.json)
    python server.py --http     # streamable-http en :8765 + endpoints REST con CORS
"""

import json
import sys
from pathlib import Path
from typing import Annotated, Literal

from fastmcp import Context, FastMCP
from fastmcp.exceptions import ToolError
from pydantic import Field
from starlette.requests import Request
from starlette.responses import JSONResponse, Response


Dificultad = Literal["baja", "media", "alta"]


def _cargar_catalogo() -> list[dict]:
    path = Path(__file__).parent / "data" / "experiencias.json"
    return json.loads(path.read_text(encoding="utf-8"))


CATALOGO: list[dict] = _cargar_catalogo()


CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    "Access-Control-Max-Age": "600",
}


mcp = FastMCP(
    name="travelguia",
    instructions=(
        "Server MCP del proyecto travelguia (app de turismo de naturaleza). "
        "Expone un catalogo mock de experiencias y un recomendador que delega "
        "el razonamiento al LLM del cliente via sampling. Empieza por la "
        "resource 'experiencias://catalogo' para ver el dataset completo."
    ),
)


@mcp.tool
def buscar_experiencias(
    zona: Annotated[
        str | None,
        Field(description="Filtro por zona (case-insensitive, substring)."),
    ] = None,
    dificultad: Annotated[
        Dificultad | None,
        Field(description="Filtro exacto de dificultad."),
    ] = None,
) -> list[dict]:
    """Busca experiencias en el catalogo aplicando filtros opcionales."""
    resultados = CATALOGO
    if zona:
        z = zona.lower()
        resultados = [e for e in resultados if z in e["zona"].lower()]
    if dificultad:
        resultados = [e for e in resultados if e["dificultad"] == dificultad]
    return resultados


@mcp.tool
async def recomendar_ruta(
    perfil: Annotated[
        str,
        Field(
            description=(
                "Descripcion libre del viajero: nivel, intereses, restricciones. "
                "Ej: 'principiante, le gustan los pajaros, fin de semana'."
            ),
            min_length=3,
        ),
    ],
    ctx: Context,
) -> str:
    """Recomienda una experiencia razonando sobre el catalogo via sampling."""
    if not perfil.strip():
        raise ToolError("'perfil' no puede estar vacio.")

    await ctx.info(f"Generando recomendacion para perfil: {perfil!r}")

    catalogo_str = "\n".join(
        f"- {e['id']}: {e['titulo']} ({e['zona']}, dificultad {e['dificultad']}, "
        f"{e['duracion_h']}h, valoracion {e['puntuacion']})"
        for e in CATALOGO
    )

    response = await ctx.sample(
        messages=(
            f"Catalogo disponible:\n{catalogo_str}\n\n"
            f"Perfil del viajero: {perfil}\n\n"
            "Recomiendale UNA experiencia del catalogo y justifica en 2 frases. "
            "Devuelve solo: '<id>: <titulo> - <razon>'."
        ),
        system_prompt="Eres un guia local conciso. Responde en espanol.",
        max_tokens=200,
    )
    return response.text


# Heuristica de scoring para clientes sin sampling (web, REST, etc.).
_KEYWORDS_DIFICULTAD = {
    "baja": ["principiante", "facil", "familia", "tranquil", "relajad", "ninos", "niño", "iniciacion", "suave", "corto"],
    "media": ["intermedio", "moderad", "medio", "habitual"],
    "alta": ["avanzad", "experto", "exigent", "duro", "dificil", "tecnic", "fuerte"],
}
_KEYWORDS_TEMA = {
    "ave": ["pajaro", "ave", "ornitolog", "aves"],
    "mar": ["mar", "kayak", "playa", "snorkel", "agua", "costa"],
    "monte": ["montana", "sendero", "senderismo", "caminar", "andar", "ruta", "pico"],
    "estrella": ["estrella", "astronom", "noche", "cielo"],
    "bici": ["bici", "ciclism", "btt"],
    "barranco": ["barranc", "rapel", "canon"],
    "volcan": ["volcan", "lava"],
    "bosque": ["bosque", "arbol", "secuoy"],
}


def _score_experiencia(exp: dict, perfil: str) -> float:
    p = perfil.lower()
    score = 0.0
    for level, kws in _KEYWORDS_DIFICULTAD.items():
        if any(k in p for k in kws) and exp["dificultad"] == level:
            score += 3
    for tema, kws in _KEYWORDS_TEMA.items():
        if any(k in p for k in kws):
            blob = (exp["titulo"] + " " + exp["zona"] + " " + exp.get("descripcion", "")).lower()
            if any(k in blob for k in kws) or tema in blob:
                score += 2
    if exp["zona"].lower() in p:
        score += 4
    score += exp["puntuacion"] * 0.3
    return score


@mcp.tool
def recomendar_local(
    perfil: Annotated[
        str,
        Field(description="Descripcion libre del viajero (nivel, intereses, zona).", min_length=3),
    ],
    max_resultados: Annotated[int, Field(ge=1, le=5)] = 3,
    dificultad: Annotated[Dificultad | None, Field(description="Filtro opcional.")] = None,
) -> list[dict]:
    """Recomendador heuristico que NO requiere sampling. Util para clientes REST/web."""
    if not perfil.strip():
        raise ToolError("'perfil' no puede estar vacio.")
    candidatos = CATALOGO
    if dificultad:
        candidatos = [e for e in candidatos if e["dificultad"] == dificultad]
    ranking = sorted(
        ((_score_experiencia(e, perfil), e) for e in candidatos),
        key=lambda x: x[0],
        reverse=True,
    )
    out = []
    for score, e in ranking[:max_resultados]:
        out.append({**e, "score": round(score, 2)})
    return out


@mcp.resource(
    "experiencias://catalogo",
    annotations={"readOnlyHint": True, "idempotentHint": True},
    mime_type="application/json",
    tags={"catalogo", "mock"},
)
def get_catalogo() -> list[dict]:
    """Catalogo completo de experiencias (mock en memoria)."""
    return CATALOGO


@mcp.prompt(
    name="plan_viaje",
    description="Genera la peticion inicial para planificar un viaje de naturaleza.",
    tags={"planning"},
)
def plan_viaje(
    destino: Annotated[str, Field(description="Zona o region objetivo del viaje.")],
    dias: Annotated[int, Field(description="Duracion en dias (1-14).", ge=1, le=14)] = 2,
) -> str:
    return (
        f"Quiero planificar un viaje de naturaleza a {destino} de {dias} dia(s). "
        "Usa la tool buscar_experiencias y la resource experiencias://catalogo "
        "para proponerme un itinerario equilibrado."
    )


# ----- Endpoints REST para clientes que no hablan MCP (browser, curl, etc.) -----
@mcp.custom_route("/api/catalogo", methods=["GET", "OPTIONS"])
async def api_catalogo(request: Request) -> Response:
    if request.method == "OPTIONS":
        return Response(status_code=204, headers=CORS_HEADERS)
    return JSONResponse(CATALOGO, headers=CORS_HEADERS)


@mcp.custom_route("/api/buscar", methods=["POST", "OPTIONS"])
async def api_buscar(request: Request) -> Response:
    if request.method == "OPTIONS":
        return Response(status_code=204, headers=CORS_HEADERS)
    body = await request.json()
    resultados = buscar_experiencias(zona=body.get("zona"), dificultad=body.get("dificultad"))
    return JSONResponse(resultados, headers=CORS_HEADERS)


@mcp.custom_route("/api/recomendar", methods=["POST", "OPTIONS"])
async def api_recomendar(request: Request) -> Response:
    if request.method == "OPTIONS":
        return Response(status_code=204, headers=CORS_HEADERS)
    body = await request.json()
    perfil = (body.get("perfil") or "").strip()
    if len(perfil) < 3:
        return JSONResponse(
            {"error": "perfil requerido (>=3 chars)"},
            status_code=400,
            headers=CORS_HEADERS,
        )
    resultados = recomendar_local(
        perfil=perfil,
        max_resultados=int(body.get("max_resultados", 3)),
        dificultad=body.get("dificultad"),
    )
    return JSONResponse(resultados, headers=CORS_HEADERS)


if __name__ == "__main__":
    if "--http" in sys.argv:
        # Transporte HTTP para web/REST. CORS via headers en cada custom_route.
        mcp.run(transport="streamable-http", host="127.0.0.1", port=8765)
    else:
        mcp.run()
