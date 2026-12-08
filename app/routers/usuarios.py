"""Rotas de usuários (listagem/consulta; cadastro é em /auth/register)."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import crud, schemas
from ..auth import get_usuario_atual
from ..database import get_db

router = APIRouter(prefix="/usuarios", tags=["usuarios"])


@router.get("", response_model=list[schemas.UsuarioRead])
def listar(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _usuario=Depends(get_usuario_atual),
):
    return crud.listar_usuarios(db, skip, limit)


@router.get("/{usuario_id}", response_model=schemas.UsuarioRead)
def buscar(
    usuario_id: int,
    db: Session = Depends(get_db),
    _usuario=Depends(get_usuario_atual),
):
    usuario = crud.buscar_usuario(db, usuario_id)
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    return usuario
