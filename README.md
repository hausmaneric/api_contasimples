# ContaSimples API

API FastAPI com SQLite, modelagem multiempresa e sincronizacao preparada para o app offline-first.

## Rodar localmente

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Usuario demo

- Email: `larissa@contasimples.local`
- Senha: `123456`

## Fluxo sugerido

1. Suba a API em `http://127.0.0.1:8000`
2. Rode o app Flutter em `C:\developer.workspace\Projetos\conta_simples`
3. Entre com o usuario demo
4. Cadastre cliente, lance divida e use `Sincronizar`

## Endpoints principais

- `POST /auth/login`
- `GET /clients`
- `POST /clients`
- `POST /debts`
- `POST /payments`
- `GET /dashboard/summary`
- `POST /sync/push`
- `GET /sync/pull`
