from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import CORS_ORIGINS
from database import Base, engine
from routers.invoices import router as invoices_router


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="SmartInvoice AI — Backend REST & Micro-Service IA",
    version="0.4.0",
    description=("Extraction structurée, score de risque, "
      "persistance ORM PostgreSQL et endpoints REST."
      ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(invoices_router)


@app.get("/health", tags=["Health"])
def health_check() -> dict:
    return {"status": "ok", "model_version": "poc-heuristic-v1"}
