"""Testes de integração da API (TestClient, banco SQLite em memória/arquivo de teste)."""
import os

os.environ["DATABASE_URL"] = "sqlite:///./test.db"

from fastapi.testclient import TestClient

from app.database import Base, engine
from app.main import app

# Recria o banco de teste do zero
Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

client = TestClient(app)


def _auth_headers():
    client.post(
        "/auth/register",
        json={"nome": "Carlos", "email": "carlos@teste.com", "senha": "senha123"},
    )
    resp = client.post(
        "/auth/login", data={"username": "carlos@teste.com", "password": "senha123"}
    )
    assert resp.status_code == 200, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


HEADERS = _auth_headers()


import uuid


def _criar_livro():
    autor = client.post("/autores", json={"nome": "Machado de Assis"}, headers=HEADERS)
    assert autor.status_code == 201, autor.text
    livro = client.post(
        "/livros",
        json={
            "titulo": "Dom Casmurro",
            "isbn": f"978-85-{uuid.uuid4().hex[:8]}",
            "ano": 1899,
            "autor_id": autor.json()["id"],
            "total_exemplares": 1,
        },
        headers=HEADERS,
    )
    assert livro.status_code == 201, livro.text
    return livro.json()


def test_health():
    assert client.get("/health").status_code == 200


def test_auth_login_invalido():
    resp = client.post(
        "/auth/login", data={"username": "carlos@teste.com", "password": "errada"}
    )
    assert resp.status_code == 401


def test_criar_e_listar_livro():
    livro = _criar_livro()
    assert livro["titulo"] == "Dom Casmurro"
    assert livro["exemplares_disponiveis"] == 1
    resp = client.get("/livros")
    assert resp.status_code == 200
    assert any(l["id"] == livro["id"] for l in resp.json())


def test_criar_livro_sem_auth_falha():
    autor = client.post("/autores", json={"nome": "Autor X"}, headers=HEADERS)
    resp = client.post(
        "/livros",
        json={"titulo": "Sem auth", "autor_id": autor.json()["id"]},
    )
    assert resp.status_code == 401


def test_emprestimo_e_devolucao_sem_multa():
    livro = _criar_livro()
    usuario_id = 1  # Carlos, criado em _auth_headers
    emp = client.post(
        "/emprestimos",
        json={"usuario_id": usuario_id, "livro_id": livro["id"]},
        headers=HEADERS,
    )
    assert emp.status_code == 201, emp.text
    assert emp.json()["multa"] == 0.0

    # Livro indisponível: segundo empréstimo deve falhar
    emp2 = client.post(
        "/emprestimos",
        json={"usuario_id": usuario_id, "livro_id": livro["id"]},
        headers=HEADERS,
    )
    assert emp2.status_code == 400

    dev = client.post(f"/emprestimos/{emp.json()['id']}/devolver", headers=HEADERS)
    assert dev.status_code == 200, dev.text
    assert dev.json()["multa"] == 0.0
    assert dev.json()["data_devolucao"] is not None

    # Devolver de novo deve falhar
    dev2 = client.post(f"/emprestimos/{emp.json()['id']}/devolver", headers=HEADERS)
    assert dev2.status_code == 400


def test_devolucao_com_multa():
    """Empréstimo com prazo de 1 dia, devolução prevista vencida -> multa > 0.

    Simula o atraso criando o empréstimo e depois retrocedendo a
    data_devolucao_prevista diretamente no banco.
    """
    from datetime import datetime, timedelta

    from app.database import SessionLocal
    from app.models import Emprestimo

    livro = _criar_livro()
    emp = client.post(
        "/emprestimos",
        json={"usuario_id": 1, "livro_id": livro["id"], "dias_prazo": 1},
        headers=HEADERS,
    )
    assert emp.status_code == 201, emp.text
    emp_id = emp.json()["id"]

    db = SessionLocal()
    registro = db.query(Emprestimo).filter(Emprestimo.id == emp_id).first()
    registro.data_devolucao_prevista = datetime.utcnow() - timedelta(days=3)
    db.commit()
    db.close()

    dev = client.post(f"/emprestimos/{emp_id}/devolver", headers=HEADERS)
    assert dev.status_code == 200, dev.text
    assert dev.json()["multa"] == 6.0  # 3 dias x R$ 2,00


def test_listar_atrasados():
    resp = client.get("/emprestimos/atrasados", headers=HEADERS)
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)
