import json

from fastapi import APIRouter, Depends, HTTPException, Query

from app.schemas import AuditEventOut
from app.security import require_auth
from app.storage import get_connection

router = APIRouter()


@router.get("", response_model=list[AuditEventOut])
def list_audit_events(
    company_id: str = Query(...),
    limit: int = Query(default=50, le=200),
    auth: dict[str, str] = Depends(require_auth),
) -> list[AuditEventOut]:
    if auth["company_id"] != company_id:
        raise HTTPException(status_code=403, detail="Empresa invalida")
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, company_id, entity_type, entity_id, action, payload, created_at
            FROM sync_events
            WHERE company_id = ?
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (company_id, limit),
        ).fetchall()

    return [
        AuditEventOut(
            id=row["id"],
            company_id=row["company_id"],
            entity_type=row["entity_type"],
            entity_id=row["entity_id"],
            action=row["action"],
            payload=json.loads(row["payload"]),
            created_at=row["created_at"],
        )
        for row in rows
    ]
