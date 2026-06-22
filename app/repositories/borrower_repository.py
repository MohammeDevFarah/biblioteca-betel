"""Repositório de membros/usuários da biblioteca."""
from datetime import datetime, date
from typing import Optional, List
from .database import DatabaseManager
from ..models.borrower import Borrower


class BorrowerRepository:
    def __init__(self):
        self.db = DatabaseManager()

    def create(self, borrower: Borrower) -> Borrower:
        with self.db.get_connection() as conn:
            cur = conn.execute(
                """INSERT INTO borrowers (nome, email, whatsapp, telefone, data_cadastro)
                   VALUES (?, ?, ?, ?, ?)""",
                (borrower.nome, borrower.email, borrower.whatsapp,
                 borrower.telefone,
                 borrower.data_cadastro.isoformat() if borrower.data_cadastro else date.today().isoformat())
            )
            borrower.id = cur.lastrowid
        return borrower

    def get_by_id(self, borrower_id: int) -> Optional[Borrower]:
        with self.db.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM borrowers WHERE id=?", (borrower_id,)
            ).fetchone()
        return self._row_to_borrower(row) if row else None

    def get_all(self) -> List[Borrower]:
        with self.db.get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM borrowers WHERE active=1 ORDER BY nome"
            ).fetchall()
        return [self._row_to_borrower(r) for r in rows]

    def search(self, term: str) -> List[Borrower]:
        like = f"%{term}%"
        with self.db.get_connection() as conn:
            rows = conn.execute(
                """SELECT * FROM borrowers
                   WHERE active=1 AND (nome LIKE ? OR email LIKE ?
                      OR whatsapp LIKE ? OR telefone LIKE ?)
                   ORDER BY nome""",
                (like, like, like, like)
            ).fetchall()
        return [self._row_to_borrower(r) for r in rows]

    def update(self, borrower: Borrower) -> bool:
        with self.db.get_connection() as conn:
            conn.execute(
                """UPDATE borrowers SET nome=?, email=?, whatsapp=?, telefone=?
                   WHERE id=?""",
                (borrower.nome, borrower.email, borrower.whatsapp,
                 borrower.telefone, borrower.id)
            )
        return True

    def deactivate(self, borrower_id: int) -> bool:
        with self.db.get_connection() as conn:
            conn.execute(
                "UPDATE borrowers SET active=0 WHERE id=?", (borrower_id,)
            )
        return True

    def count(self) -> int:
        with self.db.get_connection() as conn:
            return conn.execute(
                "SELECT COUNT(*) FROM borrowers WHERE active=1"
            ).fetchone()[0]

    def _row_to_borrower(self, row) -> Borrower:
        return Borrower(
            id=row["id"],
            nome=row["nome"],
            email=row["email"],
            whatsapp=row["whatsapp"],
            telefone=row["telefone"],
            data_cadastro=date.fromisoformat(row["data_cadastro"]) if row["data_cadastro"] else None,
            active=bool(row["active"]),
            created_at=datetime.fromisoformat(row["created_at"]) if row["created_at"] else None,
        )
