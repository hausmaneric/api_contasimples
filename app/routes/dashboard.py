from fastapi import APIRouter, Depends, HTTPException, Query

from app.schemas import SummaryOut
from app.security import require_auth
from app.storage import get_connection

router = APIRouter()


@router.get("/summary", response_model=SummaryOut)
def summary(
    company_id: str = Query(...),
    auth: dict[str, str] = Depends(require_auth),
) -> SummaryOut:
    if auth["company_id"] != company_id:
        raise HTTPException(status_code=403, detail="Empresa invalida")
    with get_connection() as conn:
        receivable_total = conn.execute(
            """
            SELECT COALESCE(SUM(amount), 0) AS total
            FROM debts
            WHERE company_id = ? AND status = 'open'
            """,
            (company_id,),
        ).fetchone()["total"]
        pending_debts = conn.execute(
            "SELECT COUNT(*) AS total FROM debts WHERE company_id = ? AND status = 'open'",
            (company_id,),
        ).fetchone()["total"]
        clients_with_balance = conn.execute(
            """
            SELECT COUNT(DISTINCT client_id) AS total
            FROM debts
            WHERE company_id = ? AND status = 'open'
            """,
            (company_id,),
        ).fetchone()["total"]
        overdue_debts = conn.execute(
            """
            SELECT COUNT(*) AS total
            FROM debts
            WHERE company_id = ?
              AND status = 'open'
              AND due_date IS NOT NULL
              AND due_date < CURRENT_TIMESTAMP
            """,
            (company_id,),
        ).fetchone()["total"]

    return SummaryOut(
        receivable_total=receivable_total,
        pending_debts=pending_debts,
        clients_with_balance=clients_with_balance,
        overdue_debts=overdue_debts,
    )
