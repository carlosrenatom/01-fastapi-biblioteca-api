"""Schemas Pydantic (entrada/saída da API)."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# --- Autor ---
class AutorBase(BaseModel):
    nome: str = Field(..., min_length=2, max_length=200)
    bio: Optional[str] = None


class AutorCreate(AutorBase):
    pass


class AutorRead(AutorBase):
    id: int
    model_config = ConfigDict(from_attributes=True)


# --- Livro ---
class LivroBase(BaseModel):
    titulo: str = Field(..., min_length=1, max_length=300)
    isbn: Optional[str] = Field(None, max_length=20)
    ano: Optional[int] = Field(None, ge=1000, le=2100)
    autor_id: int
    total_exemplares: int = Field(1, ge=1)


class LivroCreate(LivroBase):
    pass


class LivroUpdate(BaseModel):
    titulo: Optional[str] = None
    isbn: Optional[str] = None
    ano: Optional[int] = None
    autor_id: Optional[int] = None
    total_exemplares: Optional[int] = Field(None, ge=1)


class LivroRead(LivroBase):
    id: int
    exemplares_disponiveis: int
    model_config = ConfigDict(from_attributes=True)


# --- Usuário ---
class UsuarioBase(BaseModel):
    nome: str = Field(..., min_length=2, max_length=200)
    email: EmailStr


class UsuarioCreate(UsuarioBase):
    senha: str = Field(..., min_length=6)


class UsuarioRead(UsuarioBase):
    id: int
    model_config = ConfigDict(from_attributes=True)


# --- Empréstimo ---
class EmprestimoCreate(BaseModel):
    usuario_id: int
    livro_id: int
    dias_prazo: int = Field(14, ge=1, le=90)


class EmprestimoRead(BaseModel):
    id: int
    usuario_id: int
    livro_id: int
    data_emprestimo: datetime
    data_devolucao_prevista: datetime
    data_devolucao: Optional[datetime] = None
    multa: float
    atrasado: bool = False
    model_config = ConfigDict(from_attributes=True)


# --- Auth ---
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    email: EmailStr
    senha: str
