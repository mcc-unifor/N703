from typing import Optional
from datetime import datetime, timezone
from fastapi import FastAPI, Request, APIRouter
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from .cptec import Cptec
from .ibge import Ibge
from .error import CustomHTTPException

VERSAO = "1.0.0"

app = FastAPI()
router = APIRouter(prefix="/api/v1")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(CustomHTTPException)
async def custom_http_exception_handler(
    request: Request,
    exc: CustomHTTPException,
):
    return JSONResponse(
        status_code=exc.status_code,
        content=exc.body,
    )


def get_current_time():
    return (
        datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    )


@router.get("/health")
def health_check():
    cptec_status = Cptec.health_check()
    ibge_status = Ibge.health_check()

    if cptec_status["status"] == "error" or ibge_status["status"] == "error":
        return {
            "status": "degraded",
            "versao": VERSAO,
            "timestamp": get_current_time(),
            "motivo": "Serviço externo indisponível",
        }

    return {
        "status": "healthy",
        "versao": VERSAO,
        "timestamp": get_current_time(),
    }


@router.get("/clima/{nome_cidade}")
def clima_cidade(nome_cidade: str):
    previsao = Cptec.buscar_previsao_nome(nome_cidade)
    previsao["consultado_em"] = get_current_time()

    return JSONResponse(content=previsao, status_code=200)


@router.get("/cidades/{sigla_uf}")
def cidades_estado(sigla_uf: str, limite: Optional[int] = None):
    cidades = Ibge.listar_cidades_estado(sigla_uf)
    if limite is not None:
        cidades = cidades[:limite]
    payload = {
        "uf": sigla_uf.upper(),
        "cidades": cidades,
        "quantidade_retornada": len(cidades),
        "consultado_em": get_current_time(),
    }
    return JSONResponse(content=payload, status_code=200)


app.include_router(router)
