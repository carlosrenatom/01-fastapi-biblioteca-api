"""Rotas de empréstimos e devoluções."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import crud, schemas
from ..auth import get_usuario_atual
from ..database import get_db

router = APIRouter(prefix="/emprestimos", tags=["emprestimos"])


@router.get("", response_model=list[schemas.EmprestimoRead])
def listar(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _usuario=Depends(get_usuario_atual),
):
    return crud.listar_emprestimos(db, skip, limit)


@router.get("/atrasados", response_model=list[schemas.EmprestimoRead])
def listar_atrasados(
    db: Session = Depends(get_db),
    _usuario=Depends(get_usuario_atual),
):
    return crud.listar_emprestimos_atrasados(db)


@router.post("", response_model=schemas.EmprestimoRead, status_code=201)
def criar(
    dados: schemas.EmprestimoCreate,
    db: Session = Depends(get_db),
    _usuario=Depends(get_usuario_atual),
):
    return crud.criar_emprestimo(db, dados)


@router.post("/{emprestimo_id}/devolver", response_model=schemas.EmprestimoRead)
def devolver(
    emprestimo_id: int,
    db: Session = Depends(get_db),
    _usuario=Depends(get_usuario_atual),
):
    return crud.devolver_emprestimo(db, emprestimo_id)
