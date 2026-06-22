"""Repositório de empréstimos."""
from datetime import datetime, date
from typing import Optional, List
from .database import DatabaseManager
from ..models.loan import Loan


class LoanRepository:
    def __init__(self):
        self.db = DatabaseManager()

    def create(self, loan: Loan) -> Loan:
        with self.db.get_connection() as conn:
            cur = conn.execute(
                """INSERT INTO loans (exemplar_id, borrower_id, admin_id,
                                     data_retirada, data_prevista_devolucao, status)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (loan.exemplar_id, loan.borrower_id, loan.admin_id,
                 loan.data_retirada.isoformat(),
                 loan.data_prevista_devolucao.isoformat(),
                 "ativo")
            )
            loan.id = cur.lastrowid
        return loan

    def get_by_id(self, loan_id: int) -> Optional[Loan]:
        with self.db.get_connection() as conn:
            row = conn.execute(self._select_sql() + " WHERE l.id=?", (loan_id,)).fetchone()
        return self._row_to_loan(row) if row else None

    def get_active_by_borrower(self, borrower_id: int) -> Optional[Loan]:
        """Retorna o empréstimo ativo de um membro (apenas 1 permitido)."""
        with self.db.get_connection() as conn:
            row = conn.execute(
                self._select_sql() + " WHERE l.borrower_id=? AND l.status='ativo'",
                (borrower_id,)
            ).fetchone()
        return self._row_to_loan(row) if row else None

    def get_all_active(self) -> List[Loan]:
        with self.db.get_connection() as conn:
            rows = conn.execute(
                self._select_sql() + " WHERE l.status='ativo' ORDER BY l.data_prevista_devolucao"
            ).fetchall()
        return [self._row_to_loan(r) for r in rows]

    def get_overdue(self) -> List[Loan]:
        today = date.today().isoformat()
        with self.db.get_connection() as conn:
            rows = conn.execute(
                self._select_sql() + " WHERE l.status='ativo' AND l.data_prevista_devolucao < ? ORDER BY l.data_prevista_devolucao",
                (today,)
            ).fetchall()
        return [self._row_to_loan(r) for r in rows]

    def get_history_by_borrower(self, borrower_id: int) -> List[Loan]:
        with self.db.get_connection() as conn:
            rows = conn.execute(
                self._select_sql() + " WHERE l.borrower_id=? ORDER BY l.created_at DESC",
                (borrower_id,)
            ).fetchall()
        return [self._row_to_loan(r) for r in rows]

    def get_history_by_exemplar(self, exemplar_id: int) -> List[Loan]:
        with self.db.get_connection() as conn:
            rows = conn.execute(
                self._select_sql() + " WHERE l.exemplar_id=? ORDER BY l.created_at DESC",
                (exemplar_id,)
            ).fetchall()
        return [self._row_to_loan(r) for r in rows]

    def get_all(self, limit: int = 200) -> List[Loan]:
        with self.db.get_connection() as conn:
            rows = conn.execute(
                self._select_sql() + " ORDER BY l.created_at DESC LIMIT ?", (limit,)
            ).fetchall()
        return [self._row_to_loan(r) for r in rows]

    def devolver(self, loan_id: int) -> bool:
        today = date.today().isoformat()
        with self.db.get_connection() as conn:
            conn.execute(
                "UPDATE loans SET status='devolvido', data_devolucao=? WHERE id=?",
                (today, loan_id)
            )
        return True

    def count_active(self) -> int:
        with self.db.get_connection() as conn:
            return conn.execute(
                "SELECT COUNT(*) FROM loans WHERE status='ativo'"
            ).fetchone()[0]

    def count_overdue(self) -> int:
        today = date.today().isoformat()
        with self.db.get_connection() as conn:
            return conn.execute(
                "SELECT COUNT(*) FROM loans WHERE status='ativo' AND data_prevista_devolucao < ?",
                (today,)
            ).fetchone()[0]

    def _select_sql(self) -> str:
        return """
            SELECT l.*,
                   b.titulo  AS book_titulo,
                   b.autor   AS book_autor,
                   e.codigo_exemplar AS exemplar_codigo,
                   br.nome   AS borrower_nome,
                   br.whatsapp AS borrower_whatsapp,
                   br.telefone AS borrower_telefone,
                   br.email  AS borrower_email,
                   u.full_name AS admin_nome
            FROM loans l
            JOIN exemplares e  ON l.exemplar_id  = e.id
            JOIN books b       ON e.book_id       = b.id
            JOIN borrowers br  ON l.borrower_id   = br.id
            LEFT JOIN users u  ON l.admin_id      = u.id
        """

    def _row_to_loan(self, row) -> Loan:
        return Loan(
            id=row["id"],
            exemplar_id=row["exemplar_id"],
            borrower_id=row["borrower_id"],
            admin_id=row["admin_id"],
            data_retirada=date.fromisoformat(row["data_retirada"]) if row["data_retirada"] else None,
            data_prevista_devolucao=date.fromisoformat(row["data_prevista_devolucao"]) if row["data_prevista_devolucao"] else None,
            data_devolucao=date.fromisoformat(row["data_devolucao"]) if row["data_devolucao"] else None,
            status=row["status"],
            created_at=datetime.fromisoformat(row["created_at"]) if row["created_at"] else None,
            book_titulo=row["book_titulo"] or "",
            book_autor=row["book_autor"] or "",
            exemplar_codigo=row["exemplar_codigo"] or "",
            borrower_nome=row["borrower_nome"] or "",
            borrower_whatsapp=row["borrower_whatsapp"] or "",
            borrower_telefone=row["borrower_telefone"] or "",
            borrower_email=row["borrower_email"] or "",
            admin_nome=row["admin_nome"] or "",
        )
