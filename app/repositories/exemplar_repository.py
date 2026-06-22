"""Repositório de exemplares físicos."""
from datetime import datetime
from typing import Optional, List
from .database import DatabaseManager
from ..models.exemplar import Exemplar


class ExemplarRepository:
    def __init__(self):
        self.db = DatabaseManager()

    def create(self, exemplar: Exemplar) -> Exemplar:
        with self.db.get_connection() as conn:
            cur = conn.execute(
                """INSERT INTO exemplares (book_id, codigo_exemplar, status)
                   VALUES (?, ?, ?)""",
                (exemplar.book_id, exemplar.codigo_exemplar, exemplar.status)
            )
            exemplar.id = cur.lastrowid
        return exemplar

    def get_by_id(self, exemplar_id: int) -> Optional[Exemplar]:
        with self.db.get_connection() as conn:
            row = conn.execute(
                """SELECT e.*, b.titulo AS book_titulo, b.autor AS book_autor,
                          b.codigo AS book_codigo
                   FROM exemplares e JOIN books b ON e.book_id = b.id
                   WHERE e.id=?""",
                (exemplar_id,)
            ).fetchone()
        return self._row_to_exemplar(row) if row else None

    def get_by_book(self, book_id: int) -> List[Exemplar]:
        with self.db.get_connection() as conn:
            rows = conn.execute(
                """SELECT e.*, b.titulo AS book_titulo, b.autor AS book_autor,
                          b.codigo AS book_codigo
                   FROM exemplares e JOIN books b ON e.book_id = b.id
                   WHERE e.book_id=? ORDER BY e.codigo_exemplar""",
                (book_id,)
            ).fetchall()
        return [self._row_to_exemplar(r) for r in rows]

    def get_available_by_book(self, book_id: int) -> List[Exemplar]:
        with self.db.get_connection() as conn:
            rows = conn.execute(
                """SELECT e.*, b.titulo AS book_titulo, b.autor AS book_autor,
                          b.codigo AS book_codigo
                   FROM exemplares e JOIN books b ON e.book_id = b.id
                   WHERE e.book_id=? AND e.status='Disponível'
                   ORDER BY e.codigo_exemplar""",
                (book_id,)
            ).fetchall()
        return [self._row_to_exemplar(r) for r in rows]

    def get_all(self) -> List[Exemplar]:
        with self.db.get_connection() as conn:
            rows = conn.execute(
                """SELECT e.*, b.titulo AS book_titulo, b.autor AS book_autor,
                          b.codigo AS book_codigo
                   FROM exemplares e JOIN books b ON e.book_id = b.id
                   ORDER BY b.titulo, e.codigo_exemplar"""
            ).fetchall()
        return [self._row_to_exemplar(r) for r in rows]

    def update_status(self, exemplar_id: int, status: str) -> bool:
        with self.db.get_connection() as conn:
            conn.execute(
                """UPDATE exemplares SET status=?, updated_at=datetime('now','localtime')
                   WHERE id=?""",
                (status, exemplar_id)
            )
        return True

    def delete(self, exemplar_id: int) -> bool:
        with self.db.get_connection() as conn:
            conn.execute("DELETE FROM exemplares WHERE id=?", (exemplar_id,))
        return True

    def count_by_status(self) -> dict:
        with self.db.get_connection() as conn:
            rows = conn.execute(
                "SELECT status, COUNT(*) AS total FROM exemplares GROUP BY status"
            ).fetchall()
        return {r["status"]: r["total"] for r in rows}

    def count_total(self) -> int:
        with self.db.get_connection() as conn:
            return conn.execute("SELECT COUNT(*) FROM exemplares").fetchone()[0]

    def next_numero_for_book(self, book_id: int) -> int:
        """Retorna o próximo número sequencial para um exemplar, nunca reutilizando
        códigos de exemplares excluídos anteriormente."""
        with self.db.get_connection() as conn:
            rows = conn.execute(
                "SELECT codigo_exemplar FROM exemplares WHERE book_id=?", (book_id,)
            ).fetchall()
        if not rows:
            return 1
        nums = []
        for r in rows:
            try:
                nums.append(int(r["codigo_exemplar"].rsplit("-", 1)[-1]))
            except (ValueError, IndexError):
                pass
        return (max(nums) if nums else 0) + 1

    def _row_to_exemplar(self, row) -> Exemplar:
        ex = Exemplar(
            id=row["id"],
            book_id=row["book_id"],
            codigo_exemplar=row["codigo_exemplar"],
            status=row["status"],
            created_at=datetime.fromisoformat(row["created_at"]) if row["created_at"] else None,
            updated_at=datetime.fromisoformat(row["updated_at"]) if row["updated_at"] else None,
        )
        # campos de join (podem não existir em queries simples)
        try:
            ex.book_titulo = row["book_titulo"]
            ex.book_autor = row["book_autor"]
            ex.book_codigo = row["book_codigo"]
        except Exception:
            pass
        return ex
