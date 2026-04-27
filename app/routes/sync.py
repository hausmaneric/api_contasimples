import json
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query

from app.schemas import ClientOut, DebtOut, SyncPullResponse, SyncPushRequest
from app.security import require_auth
from app.storage import get_connection

router = APIRouter()


@router.post("/push")
def push(
    payload: SyncPushRequest,
    auth: dict[str, str] = Depends(require_auth),
) -> dict[str, int]:
    if auth["company_id"] != payload.company_id:
        raise HTTPException(status_code=403, detail="Empresa invalida")
    with get_connection() as conn:
        for item in payload.items:
            data = item.payload
            conn.execute(
                """
                INSERT INTO sync_events (company_id, entity_type, entity_id, action, payload, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    payload.company_id,
                    item.entity_type,
                    item.entity_id,
                    item.action,
                    json.dumps(item.payload, ensure_ascii=True),
                    item.created_at.isoformat(),
                ),
            )
            if item.entity_type == "client" and item.action == "create":
                conn.execute(
                    """
                    INSERT OR REPLACE INTO clients
                    (id, company_id, name, phone, notes, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        data["id"],
                        data["company_id"],
                        data["name"],
                        data.get("phone", ""),
                        data.get("notes", ""),
                        data["created_at"],
                        data["updated_at"],
                    ),
                )
            if item.entity_type == "client" and item.action == "update":
                conn.execute(
                    """
                    UPDATE clients
                    SET name = ?, phone = ?, notes = ?, updated_at = ?
                    WHERE id = ? AND company_id = ?
                    """,
                    (
                        data["name"],
                        data.get("phone", ""),
                        data.get("notes", ""),
                        data["updated_at"],
                        data["id"],
                        data["company_id"],
                    ),
                )
            if item.entity_type == "client" and item.action == "delete":
                conn.execute(
                    "DELETE FROM debts WHERE client_id = ? AND company_id = ?",
                    (data["id"], data["company_id"]),
                )
                conn.execute(
                    "DELETE FROM clients WHERE id = ? AND company_id = ?",
                    (data["id"], data["company_id"]),
                )
            if item.entity_type == "debt" and item.action == "create":
                conn.execute(
                    """
                    INSERT OR REPLACE INTO debts
                    (id, company_id, client_id, description, amount, created_at, due_date, status, paid_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        data["id"],
                        data["company_id"],
                        data["client_id"],
                        data["description"],
                        data["amount"],
                        data["created_at"],
                        data.get("due_date"),
                        "paid" if data.get("is_paid") == 1 else "open",
                        data.get("paid_at"),
                    ),
                )
            if item.entity_type == "debt" and item.action == "update":
                conn.execute(
                    """
                    UPDATE debts
                    SET description = ?, amount = ?, due_date = ?
                    WHERE id = ? AND company_id = ?
                    """,
                    (
                        data["description"],
                        data["amount"],
                        data.get("due_date"),
                        data["id"],
                        data["company_id"],
                    ),
                )
            if item.entity_type == "debt" and item.action == "delete":
                conn.execute(
                    "DELETE FROM payments WHERE debt_id = ? AND company_id = ?",
                    (data["id"], data["company_id"]),
                )
                conn.execute(
                    "DELETE FROM debts WHERE id = ? AND company_id = ?",
                    (data["id"], data["company_id"]),
                )
            if item.entity_type == "payment" and item.action == "pay":
                conn.execute(
                    """
                    INSERT INTO payments (id, company_id, debt_id, amount, paid_at)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        f"sync-{item.entity_id}",
                        data["company_id"],
                        data["debt_id"],
                        data["amount"],
                        data["paid_at"],
                    ),
                )
                conn.execute(
                    "UPDATE debts SET status = 'paid', paid_at = ? WHERE id = ? AND company_id = ?",
                    (data["paid_at"], data["debt_id"], data["company_id"]),
                )
    return {"accepted": len(payload.items)}


@router.get("/pull", response_model=SyncPullResponse)
def pull(
    company_id: str = Query(...),
    auth: dict[str, str] = Depends(require_auth),
) -> SyncPullResponse:
    if auth["company_id"] != company_id:
        raise HTTPException(status_code=403, detail="Empresa invalida")
    with get_connection() as conn:
        client_rows = conn.execute(
            """
            SELECT id, company_id, name, phone, notes, created_at, updated_at
            FROM clients
            WHERE company_id = ?
            ORDER BY updated_at DESC
            """,
            (company_id,),
        ).fetchall()
        debt_rows = conn.execute(
            """
            SELECT id, company_id, client_id, description, amount, created_at, due_date, status, paid_at
            FROM debts
            WHERE company_id = ?
            ORDER BY created_at DESC
            """,
            (company_id,),
        ).fetchall()

    return SyncPullResponse(
        company_id=company_id,
        generated_at=datetime.utcnow(),
        clients=[ClientOut(**dict(row)) for row in client_rows],
        debts=[DebtOut(**dict(row)) for row in debt_rows],
    )
