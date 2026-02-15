# CyberSecuritySimulator

Simulador educacional de segurança da informação com foco em risco cotidiano digital, pontuação quantitativa e ranking diário totalmente anônimo.

## Escopo implementado

- Backend em **FastAPI** para cálculo de índice de exposição e classificação por medalha.
- Persistência em **SQLAlchemy** com suporte a PostgreSQL (via `DATABASE_URL`) e SQLite para desenvolvimento.
- Tabela `resultados` com constraint de unicidade `(data, titulo)`.
- Endpoint de ranking diário Top 5.
- Endpoint de feedback pós-rodada sem coleta de identidade.

## Arquitetura

- `backend/app/main.py`: rotas da API.
- `backend/app/services.py`: regras de negócio (pontuação, medalhas e título único).
- `backend/app/models.py`: modelo de banco e constraints.
- `backend/tests/`: testes unitários e concorrência.

## Como executar

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
uvicorn app.main:app --reload
```

A documentação da API estará disponível em `http://127.0.0.1:8000/docs`.

## Endpoints principais

- `POST /resultados`: recebe dados da simulação e retorna índice, medalha e título.
- `GET /ranking/diario`: retorna Top 5 do dia.
- `POST /feedback`: recebe opções e comentário opcional.
- `GET /health`: healthcheck simples.

## Privacidade

A API não armazena nome, e-mail, IP ou qualquer identificador pessoal.
