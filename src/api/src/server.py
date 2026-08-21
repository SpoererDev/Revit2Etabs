import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

try:
    from .api_entrypoint import procesar_geometria_backend_Etabs
except ImportError:  # Permite ejecutar server.py directamente durante desarrollo local.
    from api_entrypoint import procesar_geometria_backend_Etabs

app = FastAPI(title="Revit2Etabs API")

local_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]
configured_origins = [
    origin.strip()
    for origin in os.getenv("MTWEB_ALLOWED_ORIGINS", "").split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=[*local_origins, *configured_origins],
    allow_origin_regex=os.getenv(
        "MTWEB_ORIGIN_REGEX",
        r"^https://mtweb(?:-[a-z0-9-]+)*\.vercel\.app$",
    ),
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
)

class ProcesaGeometriaRequest(BaseModel):
    revit_json_data: dict
    params: dict


@app.get("/")
@app.get("/health")
def health_check():
    return {"status": "ok", "service": "Revit2Etabs API"}

@app.post("/procesar")
def procesar_geometria(request: ProcesaGeometriaRequest):
    try:
        resultado = procesar_geometria_backend_Etabs(request.revit_json_data, request.params)
        return resultado
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("server:app", host="127.0.0.1", port=8000, reload=True)
