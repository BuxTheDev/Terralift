from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from database import engine, Base

# Import all models so SQLAlchemy registers them before create_all
import models.deal  # noqa: F401
import models.buyer  # noqa: F401
import models.contract  # noqa: F401

Base.metadata.create_all(bind=engine)

from routers import deals, buyers, contracts  # noqa: E402

app = FastAPI(title="TerraLift", description="Land wholesaling contract management platform")

app.include_router(deals.router)
app.include_router(buyers.router)
app.include_router(contracts.router)

app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def serve_ui():
    return FileResponse("static/index.html")


@app.get("/health")
def health():
    return {"status": "ok"}
