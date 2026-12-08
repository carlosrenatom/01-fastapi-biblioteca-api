"""API de Gestão de Biblioteca — FastAPI + SQLAlchemy + SQLite + JWT."""
from fastapi import FastAPI

from .database import Base, engine
from .routers import auth, autores, emprestimos, livros, usuarios

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="API de Gestão de Biblioteca",
    description="Livros, autores, usuários e empréstimos — com multa por atraso. Projeto de faculdade.",
    version="1.0.0",
)

app.include_router(auth.router)
app.include_router(autores.router)
app.include_router(livros.router)
app.include_router(usuarios.router)
app.include_router(emprestimos.router)


@app.get("/", tags=["health"])
def raiz():
    return {"status": "ok", "mensagem": "API de Gestão de Biblioteca — acesse /docs"}


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}
