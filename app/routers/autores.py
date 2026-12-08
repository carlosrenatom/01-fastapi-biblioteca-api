"""Rotas de autores."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import crud, schemas
from ..auth import get_usuario_atual
from ..database import get_db

router = APIRouter(prefix="/autores", tags=["autores"])


@router.get("", response_model=list[schemas.AutorRead])
def listar(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.listar_autores(db, skip, limit)


@router.post("", response_model=schemas.AutorRead, status_code=201)
def criar(
    dados: schemas.AutorCreate,
    db: Session = Depends(get_db),
    _usuario=Depends(get_usuario_atual),
):
    return crud.criar_autor(db, dados)


@router.get("/{autor_id}", response_model=schemas.AutorRead)
def buscar(autor_id: int, db: Session = Depends(get_db)):
    autor = crud.buscar_autor(db, autor_id)
    if not autor:
        raise HTTPException(status_code=404, detail="Autor não encontrado")
    return autor


@router.delete("/{autor_id}", status_code=204)
def remover(
    autor_id: int,
    db: Session = Depends(get_db),
    _usuario=Depends(get_usuario_atual),
):
    autor = crud.buscar_autor(db, autor_id)
    if not autor:
        raise HTTPException(status_code=404, detail="Autor não encontrado")
    db.delete(autor)
    db.commit()
    return None
