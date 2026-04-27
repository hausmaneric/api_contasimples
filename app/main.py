from fastapi import FastAPI

from app.routes import audit, auth, clients, dashboard, debts, payments, sync
from app.storage import init_db

app = FastAPI(title="ContaSimples API", version="0.1.0")


@app.on_event("startup")
def startup() -> None:
    init_db()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(audit.router, prefix="/audit", tags=["audit"])
app.include_router(clients.router, prefix="/clients", tags=["clients"])
app.include_router(debts.router, prefix="/debts", tags=["debts"])
app.include_router(payments.router, prefix="/payments", tags=["payments"])
app.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
app.include_router(sync.router, prefix="/sync", tags=["sync"])
