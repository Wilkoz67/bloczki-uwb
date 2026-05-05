from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base
from .routes.diagrams import router as diagrams_router
from . import models

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Bloczki UWB API", description="System tworzenia schematów blokowych i pseudokodu", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(diagrams_router)

@app.get("/health")
def health():
    return {"status": "ok"}
