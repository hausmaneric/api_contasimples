from datetime import datetime
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException

from app.schemas import DebtCreate, DebtOut
from app.security import require_auth
from app.storage import get_connection

router = APIRouter()


@router.post("", response_model=DebtOut)
def create_debt(
    payload: DebtCreate,
    auth: dict[str, str] = Depends(require_auth),
) -> DebtOut:
    if auth["company_id"] != payload.company_id:
        raise HTTPException(status_code=403, detail="Empresa invalida")
    debt = {
        "id": str(uuid4()),
        "company_id": payload.company_id,
        "client_id": payload.client_id,
        "description": payload.description,
        "amount": payload.amount,
        "created_at": datetime.utcnow().isoformat(),
        "due_date": payload.due_date.isoformat() if payload.due_date else None,
        "status": "open",
        "paid_at": None,
    }
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO debts (id, company_id, client_id, description, amount, created_at, due_date, status, paid_at)
            VALUES (:id, :company_id, :client_id, :description, :amount, :created_at, :due_date, :status, :paid_at)
            """,
            debt,
        )
    return DebtOut(**debt)
