from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.database import SessionLocal
from app.services.seed_lenders import seed_lenders
from app.core.database import Base, engine
from app import models
from app.routes.applications import router as applications_router
from app.routes.lenders import router as lenders_router
from app.routes.underwriting import router as underwriting_router

app = FastAPI(
    title="Lender Matching Platform",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        seed_lenders(db)
    finally:
        db.close()


@app.get("/health")
def health():
    return {"status": "ok"}


app.include_router(applications_router)
app.include_router(lenders_router)
app.include_router(underwriting_router)