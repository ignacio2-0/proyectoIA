"""Travelguia MCP server — ejercicio.

"""

from typing import Annotated, Literal

from fastmcp import Context, FastMCP
from fastmcp.exceptions import ToolError
from pydantic import Field


Dificultad = Literal["baja", "media", "alta"]


CATALOGO: list[dict] = [
    {
        "id": "exp-001",
        "titulo": "Sendero del Cares",
        "zona": "Picos de Europa",
        "dificultad": "media",
        "duracion_h": 6,
        "puntuacion": 4.7,
    },
    {
        "id": "exp-002",
        "titulo": "Travesia Pirineos en bici",
        "zona": "Pirineos",
        "dificultad": "alta",
        "duracion_h": 30,
        "puntuacion": 4.5,
    },
    {
        "id": "exp-003",
        "titulo": "Avistamiento de aves en Donana",
        "zona": "Andalucia",
        "dificultad": "baja",
        "duracion_h": 4,
        "puntuacion": 4.8,
    },
    {
        "id": "exp-004",
        "titulo": "Kayak en Costa Brava",
        "zona": "Cataluna",
        "dificultad": "media",
        "duracion_h": 3,
        "puntuacion": 4.4,
    },
]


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


if __name__ == "__main__":
    mcp.run()
