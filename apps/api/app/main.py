from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="travelguia-api", version="0.0.0")


class Health(BaseModel):
    status: str
    service: str
    version: str


@app.get("/health", response_model=Health)
def health() -> Health:
    return Health(status="ok", service="travelguia-api", version=app.version)
