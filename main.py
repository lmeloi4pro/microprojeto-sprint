from fastapi import FastAPI
from database import Base, engine
from routers.clientes import router as clientes_router
from routers.veiculos import router as veiculos_router
from routers.coberturas import router as coberturas_router
from routers.propostas import router as propostas_router

app = FastAPI(title="Seguro API")

@app.on_event("startup")
def init():
    Base.metadata.create_all(bind=engine)

# UI raiz (mantida)
from services.html_templates import ui_root_html
from fastapi.responses import HTMLResponse

@app.get("/", response_class=HTMLResponse)
def ui():
    return ui_root_html()

# Health
@app.get("/health")
def health():
    return {"ok": True}

# Routers
app.include_router(clientes_router)
app.include_router(veiculos_router)
app.include_router(coberturas_router)
app.include_router(propostas_router)