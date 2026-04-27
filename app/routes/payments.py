from datetime import datetime
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException

from app.schemas import PaymentCreate
from app.security import require_auth
from app.storage import get_connection

router = APIRouter()


@router.post("")
def create_payment(
    payload: PaymentCreate,
    auth: dict[str, str] = Depends(require_auth),
) -> dict[str, str]:
    if auth["company_id"] != payload.company_id:
        raise HTTPException(status_code=403, detail="Empresa invalida")
    payment = {
        "id": str(uuid4()),
        "company_id": payload.company_id,
        "debt_id": payload.debt_id,
        "amount": payload.amount,
        "paid_at": datetime.utcnow().isoformat(),
    }
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO payments (id, company_id, debt_id, amount, paid_at)
            VALUES (:id, :company_id, :debt_id, :amount, :paid_at)
            """,
            payment,
        )
        conn.execute(
            "UPDATE debts SET status = 'paid', paid_at = ? WHERE id = ? AND company_id = ?",
            (payment["paid_at"], payload.debt_id, payload.company_id),
        )
    return {"status": "paid"}
