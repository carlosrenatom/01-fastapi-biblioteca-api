"""Rotas de livros."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import crud, schemas
from ..auth import get_usuario_atual
from ..database import get_db

router = APIRouter(prefix="/livros", tags=["livros"])


@router.get("", response_model=list[schemas.LivroRead])
def listar(busca: str | None = None, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.listar_livros(db, skip, limit, busca)


@router.post("", response_model=schemas.LivroRead, status_code=201)
def criar(
    dados: schemas.LivroCreate,
    db: Session = Depends(get_db),
    _usuario=Depends(get_usuario_atual),
):
    return crud.criar_livro(db, dados)


@router.get("/{livro_id}", response_model=schemas.LivroRead)
def buscar(livro_id: int, db: Session = Depends(get_db)):
    livro = crud.buscar_livro(db, livro_id)
    if not livro:
        raise HTTPException(status_code=404, detail="Livro não encontrado")
    return livro


@router.put("/{livro_id}", response_model=schemas.LivroRead)
def atualizar(
    livro_id: int,
    dados: schemas.LivroUpdate,
    db: Session = Depends(get_db),
    _usuario=Depends(get_usuario_atual),
):
    livro = crud.buscar_livro(db, livro_id)
    if not livro:
        raise HTTPException(status_code=404, detail="Livro não encontrado")
    for campo, valor in dados.model_dump(exclude_unset=True).items():
        setattr(livro, campo, valor)
    db.commit()
    db.refresh(livro)
    return livro


@router.delete("/{livro_id}", status_code=204)
def remover(
    livro_id: int,
    db: Session = Depends(get_db),
    _usuario=Depends(get_usuario_atual),
):
    livro = crud.buscar_livro(db, livro_id)
    if not livro:
        raise HTTPException(status_code=404, detail="Livro não encontrado")
    db.delete(livro)
    db.commit()
    return None
