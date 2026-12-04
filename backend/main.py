from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from backend.database import testar_conexao
from backend.routes import pecas, montadoras, localizacoes

app = FastAPI(
    title="API - Sistema de Estoque de Autopeças",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(pecas.router)
app.include_router(montadoras.router)
app.include_router(localizacoes.router)

@app.get("/")
def root():
    return {"mensagem": "API de Estoque de Autopeças ativa."}

@app.get("/health")
def health_check():
    try:
        testar_conexao()
        return {"status": "ok", "banco_de_dados": "conectado"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro de conexão com MySQL: {e}")