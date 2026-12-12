from contextlib import asynccontextmanager

from app.database import Base, engine
from app.routes import router
from fastapi import FastAPI


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Delivery Evaluations",
    docs_url="/evaluations/docs",
    openapi_url="/evaluations/openapi.json",
    lifespan=lifespan
)

app.include_router(router)