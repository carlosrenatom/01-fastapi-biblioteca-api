"""Operações de banco (CRUD) e regras de negócio de empréstimos."""
from datetime import datetime, timedelta

from fastapi import HTTPException
from sqlalchemy.orm import Session

from . import models, schemas
from .auth import hash_senha

MULTA_POR_DIA_ATRASO = 2.0  # R$ 2,00 por dia de atraso
PRAZO_PADRAO_DIAS = 14


# --- Autores ---
def criar_autor(db: Session, dados: schemas.AutorCreate):
    autor = models.Autor(**dados.model_dump())
    db.add(autor)
    db.commit()
    db.refresh(autor)
    return autor


def listar_autores(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Autor).offset(skip).limit(limit).all()


def buscar_autor(db: Session, autor_id: int):
    return db.query(models.Autor).filter(models.Autor.id == autor_id).first()


# --- Livros ---
def criar_livro(db: Session, dados: schemas.LivroCreate):
    if not buscar_autor(db, dados.autor_id):
        raise HTTPException(status_code=404, detail="Autor não encontrado")
    livro = models.Livro(
        **dados.model_dump(),
        exemplares_disponiveis=dados.total_exemplares,
    )
    db.add(livro)
    db.commit()
    db.refresh(livro)
    return livro


def listar_livros(db: Session, skip: int = 0, limit: int = 100, busca: str | None = None):
    q = db.query(models.Livro)
    if busca:
        q = q.filter(models.Livro.titulo.ilike(f"%{busca}%"))
    return q.offset(skip).limit(limit).all()


def buscar_livro(db: Session, livro_id: int):
    return db.query(models.Livro).filter(models.Livro.id == livro_id).first()


# --- Usuários ---
def criar_usuario(db: Session, dados: schemas.UsuarioCreate):
    existente = db.query(models.Usuario).filter(models.Usuario.email == dados.email).first()
    if existente:
        raise HTTPException(status_code=400, detail="E-mail já cadastrado")
    usuario = models.Usuario(
        nome=dados.nome, email=dados.email, senha_hash=hash_senha(dados.senha)
    )
    db.add(usuario)
    db.commit()
    db.refresh(usuario)
    return usuario


def listar_usuarios(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Usuario).offset(skip).limit(limit).all()


def buscar_usuario(db: Session, usuario_id: int):
    return db.query(models.Usuario).filter(models.Usuario.id == usuario_id).first()


# --- Empréstimos ---
def criar_emprestimo(db: Session, dados: schemas.EmprestimoCreate):
    usuario = buscar_usuario(db, dados.usuario_id)
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    livro = buscar_livro(db, dados.livro_id)
    if not livro:
        raise HTTPException(status_code=404, detail="Livro não encontrado")
    if livro.exemplares_disponiveis <= 0:
        raise HTTPException(status_code=400, detail="Livro indisponível para empréstimo")

    agora = datetime.utcnow()
    emprestimo = models.Emprestimo(
        usuario_id=dados.usuario_id,
        livro_id=dados.livro_id,
        data_emprestimo=agora,
        data_devolucao_prevista=agora + timedelta(days=dados.dias_prazo),
    )
    livro.exemplares_disponiveis -= 1
    db.add(emprestimo)
    db.commit()
    db.refresh(emprestimo)
    return emprestimo


def devolver_emprestimo(db: Session, emprestimo_id: int):
    emprestimo = db.query(models.Emprestimo).filter(models.Emprestimo.id == emprestimo_id).first()
    if not emprestimo:
        raise HTTPException(status_code=404, detail="Empréstimo não encontrado")
    if emprestimo.data_devolucao is not None:
        raise HTTPException(status_code=400, detail="Empréstimo já devolvido")

    agora = datetime.utcnow()
    emprestimo.data_devolucao = agora
    dias_atraso = (agora.date() - emprestimo.data_devolucao_prevista.date()).days
    emprestimo.multa = MULTA_POR_DIA_ATRASO * dias_atraso if dias_atraso > 0 else 0.0

    livro = buscar_livro(db, emprestimo.livro_id)
    if livro:
        livro.exemplares_disponiveis += 1
    db.commit()
    db.refresh(emprestimo)
    return emprestimo


def listar_emprestimos(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Emprestimo).offset(skip).limit(limit).all()


def listar_emprestimos_atrasados(db: Session):
    agora = datetime.utcnow()
    return (
        db.query(models.Emprestimo)
        .filter(
            models.Emprestimo.data_devolucao.is_(None),
            models.Emprestimo.data_devolucao_prevista < agora,
        )
        .all()
    )
