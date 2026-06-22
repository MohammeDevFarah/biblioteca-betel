"""Repositório de baixas de exemplares."""
from datetime import datetime, date
from typing import Optional, List
from .database import DatabaseManager
from ..models.baixa import Baixa


class BaixaRepository:
    def __init__(self):
        self.db = DatabaseManager()

    def create(self, baixa: Baixa) -> Baixa:
        with self.db.get_connection() as conn:
            cur = conn.execute(
                """INSERT INTO baixas (exemplar_id, motivo, observacao, data, responsavel_id)
                   VALUES (?, ?, ?, ?, ?)""",
                (baixa.exemplar_id, baixa.motivo, baixa.observacao,
                 baixa.data.isoformat() if baixa.data else date.today().isoformat(),
                 baixa.responsavel_id)
            )
            baixa.id = cur.lastrowid
        return baixa

    def get_all(self) -> List[Baixa]:
        with self.db.get_connection() as conn:
            rows = conn.execute(
                """SELECT bx.*,
                          e.codigo_exemplar,
                          b.titulo AS book_titulo,
                          u.full_name AS responsavel_nome
                   FROM baixas bx
                   JOIN exemplares e ON bx.exemplar_id = e.id
                   JOIN books b      ON e.book_id = b.id
                   LEFT JOIN users u ON bx.responsavel_id = u.id
                   ORDER BY bx.created_at DESC"""
            ).fetchall()
        return [self._row_to_baixa(r) for r in rows]

    def _row_to_baixa(self, row) -> Baixa:
        return Baixa(
            id=row["id"],
            exemplar_id=row["exemplar_id"],
            motivo=row["motivo"],
            observacao=row["observacao"],
            data=date.fromisoformat(row["data"]) if row["data"] else None,
            responsavel_id=row["responsavel_id"],
            created_at=datetime.fromisoformat(row["created_at"]) if row["created_at"] else None,
            exemplar_codigo=row["codigo_exemplar"] or "",
            book_titulo=row["book_titulo"] or "",
            responsavel_nome=row["responsavel_nome"] or "",
        )
