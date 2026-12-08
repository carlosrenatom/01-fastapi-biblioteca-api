"""Rotas de autenticação: registro e login."""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from .. import crud, schemas
from ..auth import criar_token_acesso, verificar_senha
from ..database import get_db
from ..models import Usuario

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=schemas.UsuarioRead, status_code=201)
def registrar(dados: schemas.UsuarioCreate, db: Session = Depends(get_db)):
    return crud.criar_usuario(db, dados)


@router.post("/login", response_model=schemas.Token)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    usuario = db.query(Usuario).filter(Usuario.email == form.username).first()
    if not usuario or not verificar_senha(form.password, usuario.senha_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-mail ou senha inválidos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = criar_token_acesso({"sub": usuario.email})
    return {"access_token": token, "token_type": "bearer"}
