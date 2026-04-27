from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    email: str
    password: str


class LoginResponse(BaseModel):
    user_id: str
    user_name: str
    company_id: str
    company_name: str
    access_token: str


class RegisterRequest(BaseModel):
    company_name: str = Field(min_length=2, max_length=120)
    company_slug: str = Field(min_length=2, max_length=120)
    user_name: str = Field(min_length=2, max_length=120)
    email: str
    password: str = Field(min_length=6, max_length=120)


class ClientCreate(BaseModel):
    company_id: str
    name: str = Field(min_length=2, max_length=120)
    phone: str = Field(default="")
    notes: str = Field(default="")


class ClientOut(BaseModel):
    id: str
    company_id: str
    name: str
    phone: str
    notes: str
    created_at: datetime
    updated_at: datetime


class DebtCreate(BaseModel):
    company_id: str
    client_id: str
    description: str = Field(min_length=2, max_length=180)
    amount: float = Field(gt=0)
    due_date: datetime | None = None


class DebtOut(BaseModel):
    id: str
    company_id: str
    client_id: str
    description: str
    amount: float
    created_at: datetime
    due_date: datetime | None
    status: str
    paid_at: datetime | None = None


class PaymentCreate(BaseModel):
    company_id: str
    debt_id: str
    amount: float = Field(gt=0)


class SummaryOut(BaseModel):
    receivable_total: float
    pending_debts: int
    clients_with_balance: int
    overdue_debts: int


class SyncPushItem(BaseModel):
    entity_type: str
    entity_id: str
    action: str
    payload: dict
    created_at: datetime


class SyncPushRequest(BaseModel):
    company_id: str
    items: list[SyncPushItem]


class SyncPullResponse(BaseModel):
    company_id: str
    generated_at: datetime
    clients: list[ClientOut]
    debts: list[DebtOut]


class AuditEventOut(BaseModel):
    id: int
    company_id: str
    entity_type: str
    entity_id: str
    action: str
    payload: dict
    created_at: datetime
