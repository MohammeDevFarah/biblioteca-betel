"""Repositório de obras (títulos)."""
from datetime import datetime
from typing import Optional, List
from .database import DatabaseManager
from ..models.book import Book


class BookRepository:
    def __init__(self):
        self.db = DatabaseManager()

    def create(self, book: Book) -> Book:
        with self.db.get_connection() as conn:
            cur = conn.execute(
                """INSERT INTO books (codigo, titulo, autor, editora, ano, genero,
                                     tema_livre, observacoes, created_by)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (book.codigo, book.titulo, book.autor, book.editora, book.ano,
                 book.genero, book.tema_livre, book.observacoes, book.created_by)
            )
            book.id = cur.lastrowid
        return book

    def get_by_id(self, book_id: int) -> Optional[Book]:
        with self.db.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM books WHERE id=?", (book_id,)
            ).fetchone()
        return self._row_to_book(row) if row else None

    def get_by_codigo(self, codigo: str) -> Optional[Book]:
        with self.db.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM books WHERE codigo=?", (codigo,)
            ).fetchone()
        return self._row_to_book(row) if row else None

    def find_duplicate(self, titulo: str, autor: str, exclude_id: int = None) -> Optional[Book]:
        with self.db.get_connection() as conn:
            if exclude_id:
                row = conn.execute(
                    "SELECT * FROM books WHERE LOWER(titulo)=LOWER(?) AND LOWER(autor)=LOWER(?) AND id!=?",
                    (titulo, autor, exclude_id)
                ).fetchone()
            else:
                row = conn.execute(
                    "SELECT * FROM books WHERE LOWER(titulo)=LOWER(?) AND LOWER(autor)=LOWER(?)",
                    (titulo, autor)
                ).fetchone()
        return self._row_to_book(row) if row else None

    def get_all(self) -> List[Book]:
        with self.db.get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM books ORDER BY titulo"
            ).fetchall()
        return [self._row_to_book(r) for r in rows]

    def search(self, term: str) -> List[Book]:
        like = f"%{term}%"
        with self.db.get_connection() as conn:
            rows = conn.execute(
                """SELECT * FROM books
                   WHERE titulo LIKE ? OR autor LIKE ? OR editora LIKE ?
                      OR codigo LIKE ? OR genero LIKE ? OR tema_livre LIKE ?
                   ORDER BY titulo""",
                (like, like, like, like, like, like)
            ).fetchall()
        return [self._row_to_book(r) for r in rows]

    def update(self, book: Book) -> bool:
        with self.db.get_connection() as conn:
            conn.execute(
                """UPDATE books SET codigo=?, titulo=?, autor=?, editora=?, ano=?,
                                    genero=?, tema_livre=?, observacoes=?,
                                    updated_at=datetime('now','localtime')
                   WHERE id=?""",
                (book.codigo, book.titulo, book.autor, book.editora, book.ano,
                 book.genero, book.tema_livre, book.observacoes, book.id)
            )
        return True

    def delete(self, book_id: int) -> bool:
        with self.db.get_connection() as conn:
            conn.execute("DELETE FROM books WHERE id=?", (book_id,))
        return True

    def next_codigo(self) -> str:
        """Gera o próximo código sequencial de obra."""
        with self.db.get_connection() as conn:
            row = conn.execute(
                "SELECT MAX(CAST(codigo AS INTEGER)) FROM books"
            ).fetchone()
        last = row[0] or 0
        return str(last + 1).zfill(4)

    def count(self) -> int:
        with self.db.get_connection() as conn:
            return conn.execute("SELECT COUNT(*) FROM books").fetchone()[0]

    def _row_to_book(self, row) -> Book:
        return Book(
            id=row["id"],
            codigo=row["codigo"],
            titulo=row["titulo"],
            autor=row["autor"],
            editora=row["editora"],
            ano=row["ano"],
            genero=row["genero"],
            tema_livre=row["tema_livre"],
            observacoes=row["observacoes"],
            created_at=datetime.fromisoformat(row["created_at"]) if row["created_at"] else None,
            updated_at=datetime.fromisoformat(row["updated_at"]) if row["updated_at"] else None,
            created_by=row["created_by"],
        )
