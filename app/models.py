"""Modelos SQLAlchemy: Autor, Livro, Usuario e Emprestimo."""
from datetime import datetime

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from .database import Base


class Autor(Base):
    __tablename__ = "autores"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(200), nullable=False, index=True)
    bio = Column(Text, nullable=True)

    livros = relationship("Livro", back_populates="autor", cascade="all, delete-orphan")


class Livro(Base):
    __tablename__ = "livros"

    id = Column(Integer, primary_key=True, index=True)
    titulo = Column(String(300), nullable=False, index=True)
    isbn = Column(String(20), unique=True, nullable=True, index=True)
    ano = Column(Integer, nullable=True)
    autor_id = Column(Integer, ForeignKey("autores.id"), nullable=False)
    total_exemplares = Column(Integer, nullable=False, default=1)
    exemplares_disponiveis = Column(Integer, nullable=False, default=1)

    autor = relationship("Autor", back_populates="livros")
    emprestimos = relationship("Emprestimo", back_populates="livro")


class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(200), nullable=False)
    email = Column(String(200), unique=True, nullable=False, index=True)
    senha_hash = Column(String(200), nullable=False)

    emprestimos = relationship("Emprestimo", back_populates="usuario")


class Emprestimo(Base):
    __tablename__ = "emprestimos"

    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    livro_id = Column(Integer, ForeignKey("livros.id"), nullable=False)
    data_emprestimo = Column(DateTime, nullable=False, default=datetime.utcnow)
    data_devolucao_prevista = Column(DateTime, nullable=False)
    data_devolucao = Column(DateTime, nullable=True)
    multa = Column(Float, nullable=False, default=0.0)

    usuario = relationship("Usuario", back_populates="emprestimos")
    livro = relationship("Livro", back_populates="emprestimos")

    @property
    def atrasado(self) -> bool:
        if self.data_devolucao is not None:
            return False
        return datetime.utcnow() > self.data_devolucao_prevista
