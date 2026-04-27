from datetime import datetime
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Query

from app.schemas import ClientCreate, ClientOut
from app.security import require_auth
from app.storage import get_connection

router = APIRouter()


@router.get("", response_model=list[ClientOut])
def list_clients(
    company_id: str = Query(...),
    search: str = Query(default=""),
    auth: dict[str, str] = Depends(require_auth),
) -> list[ClientOut]:
    if auth["company_id"] != company_id:
        raise HTTPException(status_code=403, detail="Empresa invalida")
    like = f"%{search}%"
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, company_id, name, phone, notes, created_at, updated_at
            FROM clients
            WHERE company_id = ? AND name LIKE ?
            ORDER BY updated_at DESC
            """,
            (company_id, like),
        ).fetchall()
    return [ClientOut(**dict(row)) for row in rows]


@router.post("", response_model=ClientOut)
def create_client(
    payload: ClientCreate,
    auth: dict[str, str] = Depends(require_auth),
) -> ClientOut:
    if auth["company_id"] != payload.company_id:
        raise HTTPException(status_code=403, detail="Empresa invalida")
    now = datetime.utcnow().isoformat()
    client = {
        "id": str(uuid4()),
        "company_id": payload.company_id,
        "name": payload.name,
        "phone": payload.phone,
        "notes": payload.notes,
        "created_at": now,
        "updated_at": now,
    }
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO clients (id, company_id, name, phone, notes, created_at, updated_at)
            VALUES (:id, :company_id, :name, :phone, :notes, :created_at, :updated_at)
            """,
            client,
        )
    return ClientOut(**client)
