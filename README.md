# API de Gestão de Biblioteca — FastAPI

API REST para gerenciar uma biblioteca: **livros, autores, usuários e empréstimos**, com cálculo de **multa por atraso** (R$ 2,00/dia) e listagem de empréstimos atrasados.

Projeto 1 do guia *Projetos Open Source para Faculdade* — feito para ser um projeto de software de faculdade, pronto para o GitHub.

## Tecnologias

- **Python 3.12** + **FastAPI** — API rápida, com documentação automática
- **SQLAlchemy** + **SQLite** — banco local, sem servidor externo
- **JWT (PyJWT)** + **bcrypt** — autenticação e senha com hash
- **pytest + httpx/TestClient** — testes de integração

## Como rodar localmente

```bash
# 1. Criar e ativar o ambiente virtual
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 2. Instalar dependências
pip install -r requirements.txt

# 3. (Opcional) configurar variáveis de ambiente
cp .env.example .env

# 4. Subir o servidor
uvicorn app.main:app --reload
```

Acesse:

- **Documentação interativa (Swagger):** http://127.0.0.1:8000/docs
- **Documentação alternativa (ReDoc):** http://127.0.0.1:8000/redoc
- **Health check:** http://127.0.0.1:8000/health

### Com Docker

```bash
docker compose up --build
# ou: docker build -t biblioteca-api . && docker run -p 8000:8000 biblioteca-api
```

## Endpoints principais

| Método | Rota | Descrição | Auth |
| ------ | ---- | --------- | ---- |
| GET | `/health` | Status da API | — |
| POST | `/auth/register` | Cadastrar usuário | — |
| POST | `/auth/login` | Login (retorna JWT) | — |
| GET | `/livros` | Listar livros (`?busca=`) | — |
| POST | `/livros` | Criar livro | JWT |
| GET | `/livros/{id}` | Buscar livro | — |
| PUT / DELETE | `/livros/{id}` | Atualizar / remover livro | JWT |
| GET / POST | `/autores` | Listar / criar autor | POST: JWT |
| GET | `/usuarios` | Listar usuários | JWT |
| GET / POST | `/emprestimos` | Listar / criar empréstimo | JWT |
| GET | `/emprestimos/atrasados` | Empréstimos atrasados | JWT |
| POST | `/emprestimos/{id}/devolver` | Devolver (calcula multa) | JWT |

**Regras de negócio:**
- Empréstimo só é criado se houver exemplar disponível; o estoque diminui na hora.
- Devolução fora do prazo gera multa de **R$ 2,00 por dia de atraso**.
- Devolver um empréstimo já devolvido retorna erro 400.
- Prazo padrão: 14 dias (ajustável com `dias_prazo` na criação).

## Exemplos com curl

```bash
# Registrar e logar
curl -X POST http://127.0.0.1:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"nome": "Carlos", "email": "carlos@exemplo.com", "senha": "senha123"}'

TOKEN=$(curl -s -X POST http://127.0.0.1:8000/auth/login \
  -d "username=carlos@exemplo.com&password=senha123" | python3 -c "import sys, json; print(json.load(sys.stdin)['access_token'])")

# Criar autor e livro
curl -X POST http://127.0.0.1:8000/autores \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"nome": "Machado de Assis"}'

curl -X POST http://127.0.0.1:8000/livros \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"titulo": "Dom Casmurro", "isbn": "978-85-01-00001-1", "ano": 1899, "autor_id": 1, "total_exemplares": 3}'

# Emprestar e devolver
curl -X POST http://127.0.0.1:8000/emprestimos \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"usuario_id": 1, "livro_id": 1}'

curl -X POST http://127.0.0.1:8000/emprestimos/1/devolver \
  -H "Authorization: Bearer $TOKEN"
```

## Testes

```bash
pytest -v
```

Os testes cobrem: health check, login válido/inválido, criação/listagem de livros, escrita sem autenticação (401), empréstimo, bloqueio de livro indisponível, devolução sem multa, devolução com multa (R$ 6,00 em 3 dias de atraso) e listagem de atrasados.

## Estrutura do projeto

```
01-fastapi-biblioteca-api/
├── app/
│   ├── main.py          # FastAPI app, inclui os routers
│   ├── models.py        # Autor, Livro, Usuario, Emprestimo (SQLAlchemy)
│   ├── schemas.py       # Schemas Pydantic de entrada/saída
│   ├── crud.py          # CRUD + regras de empréstimo/multa
│   ├── database.py      # Engine SQLite, SessionLocal, get_db
│   ├── auth.py          # bcrypt + JWT + get_usuario_atual
│   └── routers/
│       ├── auth.py      # /auth/register, /auth/login
│       ├── autores.py   # /autores
│       ├── livros.py    # /livros
│       ├── usuarios.py  # /usuarios
│       └── emprestimos.py  # /emprestimos, /atrasados, /devolver
├── tests/
│   └── test_api.py      # Testes de integração
├── .github/workflows/ci.yml  # GitHub Actions: pytest a cada push/PR
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

## Licença

MIT — veja [LICENSE](LICENSE). Copyright (c) 2026 Carlos.

## Créditos e referências

- [FastAPI](https://github.com/fastapi/fastapi) — licença MIT — framework usado como base da API
- [SQLAlchemy](https://www.sqlalchemy.org/) — ORM
- Documentação oficial do FastAPI: https://fastapi.tiangolo.com/
