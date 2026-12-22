from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

from app.config import settings
from app.routers import (
    admin,
    analise,
    auth,
    aniversariantes,
    avaliacoes,
    chaves,
    calendario,
    content,
    criacao,
    producao,
    dashboard,
    desempenho,
    email,
    ferramentas,
    inspiracoes,
    integracoes,
    linkedin,
    marca,
    tiktok,
    media,
    pautas,
    presenca,
    public,
    roteiros,
    sons,
)

if settings.ENVIRONMENT != "development" and settings.JWT_SECRET == "dev-secret-change-in-production":
    raise RuntimeError(
        "JWT_SECRET must be set via environment variable in non-development environments."
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler = None
    if settings.ENABLE_SCHEDULER:
        from app.scheduler import criar_scheduler

        scheduler = criar_scheduler()
        scheduler.start()
    yield
    if scheduler is not None:
        scheduler.shutdown(wait=False)


app = FastAPI(title="Marketing OS API", lifespan=lifespan)

# Respostas acima de 1 KB vão comprimidas (o nginx da API não comprime JSON): /content e /pautas passavam de 1 MB.
app.add_middleware(GZipMiddleware, minimum_size=1000)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.CORS_ORIGINS.split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(pautas.router)
app.include_router(content.router)
app.include_router(public.router)
app.include_router(email.router)
app.include_router(calendario.router)
app.include_router(dashboard.router)
app.include_router(integracoes.router)
app.include_router(media.router)
app.include_router(aniversariantes.router)
app.include_router(avaliacoes.router)
app.include_router(inspiracoes.router)
app.include_router(sons.router)
app.include_router(roteiros.router)
app.include_router(analise.router)
app.include_router(chaves.router)
app.include_router(presenca.router)
app.include_router(linkedin.router)
app.include_router(tiktok.router)
app.include_router(desempenho.router)
app.include_router(ferramentas.router)
app.include_router(criacao.router)
app.include_router(producao.router)
app.include_router(marca.router)
app.include_router(admin.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
