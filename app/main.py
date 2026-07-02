from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from app.api.health import router as health_router
from app.api.products import router as products_router
from shared.config import (
    ALLOWED_HEADERS,
    ALLOWED_METHODS,
    ALLOWED_ORIGINS,
    DESCRIPTION,
    PROJECT_NAME,
    VERSION,
)

app = FastAPI(title=PROJECT_NAME, description=DESCRIPTION, version=VERSION)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=ALLOWED_METHODS,
    allow_headers=ALLOWED_HEADERS,
)

app.include_router(health_router)
app.include_router(products_router, prefix="/api/v1")


@app.get("/")
async def read_root():
    return {"message": "¡Proyecto FastAPI funcionando con Docker y Postgres!"}
