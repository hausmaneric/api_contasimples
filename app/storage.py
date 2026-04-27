from __future__ import annotations

import hashlib
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "conta_simples.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS companies (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                slug TEXT NOT NULL UNIQUE
            );
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                company_id TEXT NOT NULL,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS clients (
                id TEXT PRIMARY KEY,
                company_id TEXT NOT NULL,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                notes TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS debts (
                id TEXT PRIMARY KEY,
                company_id TEXT NOT NULL,
                client_id TEXT NOT NULL,
                description TEXT NOT NULL,
                amount REAL NOT NULL,
                created_at TEXT NOT NULL,
                due_date TEXT,
                status TEXT NOT NULL DEFAULT 'open',
                paid_at TEXT
            );
            CREATE TABLE IF NOT EXISTS payments (
                id TEXT PRIMARY KEY,
                company_id TEXT NOT NULL,
                debt_id TEXT NOT NULL,
                amount REAL NOT NULL,
                paid_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS sync_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company_id TEXT NOT NULL,
                entity_type TEXT NOT NULL,
                entity_id TEXT NOT NULL,
                action TEXT NOT NULL,
                payload TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )

        company_count = conn.execute(
            "SELECT COUNT(*) AS total FROM companies"
        ).fetchone()["total"]
        if company_count == 0:
            conn.execute(
                "INSERT INTO companies (id, name, slug) VALUES (?, ?, ?)",
                ("empresa-demo", "Mercearia Boa Conta", "mercearia-boa-conta"),
            )
            conn.execute(
                """
                INSERT INTO users (id, company_id, name, email, password_hash)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    "u-admin",
                    "empresa-demo",
                    "Larissa",
                    "larissa@contasimples.local",
                    hash_password("123456"),
                ),
            )


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()
