from uuid import uuid4

from fastapi import APIRouter, HTTPException

from app.schemas import LoginRequest, LoginResponse, RegisterRequest
from app.security import create_access_token
from app.storage import get_connection, hash_password

router = APIRouter()


@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest) -> LoginResponse:
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT users.id, users.name, users.company_id, companies.name AS company_name,
                   users.password_hash
            FROM users
            JOIN companies ON companies.id = users.company_id
            WHERE users.email = ?
            """,
            (payload.email,),
        ).fetchone()

    if row is None or row["password_hash"] != hash_password(payload.password):
        raise HTTPException(status_code=401, detail="Credenciais invalidas")

    return LoginResponse(
        user_id=row["id"],
        user_name=row["name"],
        company_id=row["company_id"],
        company_name=row["company_name"],
        access_token=create_access_token(
            user_id=row["id"],
            company_id=row["company_id"],
            email=payload.email,
        ),
    )


@router.post("/register", response_model=LoginResponse)
def register(payload: RegisterRequest) -> LoginResponse:
    with get_connection() as conn:
        existing = conn.execute(
            "SELECT id FROM users WHERE email = ?",
            (payload.email,),
        ).fetchone()
        if existing is not None:
            raise HTTPException(status_code=409, detail="Email ja cadastrado")

        company = conn.execute(
            "SELECT id FROM companies WHERE slug = ?",
            (payload.company_slug,),
        ).fetchone()
        if company is not None:
            raise HTTPException(status_code=409, detail="Slug da empresa ja existe")

        company_id = str(uuid4())
        user_id = str(uuid4())
        conn.execute(
            "INSERT INTO companies (id, name, slug) VALUES (?, ?, ?)",
            (company_id, payload.company_name, payload.company_slug),
        )
        conn.execute(
            """
            INSERT INTO users (id, company_id, name, email, password_hash)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                user_id,
                company_id,
                payload.user_name,
                payload.email,
                hash_password(payload.password),
            ),
        )

    return LoginResponse(
        user_id=user_id,
        user_name=payload.user_name,
        company_id=company_id,
        company_name=payload.company_name,
        access_token=create_access_token(
            user_id=user_id,
            company_id=company_id,
            email=payload.email,
        ),
    )
