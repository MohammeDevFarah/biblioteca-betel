"""Serviço de gestão de obras e exemplares."""
from typing import List, Optional, Tuple
from ..repositories.book_repository import BookRepository
from ..repositories.exemplar_repository import ExemplarRepository
from ..models.book import Book
from ..models.exemplar import Exemplar
from .log_service import LogService


class BookService:
    def __init__(self, auth_service=None):
        self.book_repo = BookRepository()
        self.exemplar_repo = ExemplarRepository()
        self.log = LogService()
        self.auth = auth_service

    def _current_user_id(self):
        return self.auth.current_user.id if self.auth and self.auth.current_user else None

    def _current_username(self):
        return self.auth.current_user.username if self.auth and self.auth.current_user else ""

    # ── Obras ─────────────────────────────────────────────────────────────────
    def check_duplicate(self, titulo: str, autor: str, exclude_id: int = None) -> Optional[Book]:
        return self.book_repo.find_duplicate(titulo, autor, exclude_id)

    def create_book(self, book: Book) -> Tuple[bool, str, Optional[Book]]:
        book.codigo = book.codigo or self.book_repo.next_codigo()
        book.created_by = self._current_user_id()
        created = self.book_repo.create(book)
        # Cria o primeiro exemplar automaticamente
        self._add_exemplar(created.id, created.codigo)
        self.log.log(
            action=f"Obra cadastrada: [{created.codigo}] {created.titulo} - {created.autor}",
            module="Acervo",
            user_id=self._current_user_id(),
            username=self._current_username()
        )
        return True, f"Obra '{created.titulo}' cadastrada com sucesso.", created

    def update_book(self, book: Book) -> Tuple[bool, str]:
        self.book_repo.update(book)
        self.log.log(
            action=f"Obra alterada: [{book.codigo}] {book.titulo}",
            module="Acervo",
            user_id=self._current_user_id(),
            username=self._current_username()
        )
        return True, "Obra atualizada com sucesso."

    def delete_book(self, book_id: int) -> Tuple[bool, str]:
        if not (self.auth and self.auth.is_master):
            return False, "Apenas Admin Master pode excluir obras."
        book = self.book_repo.get_by_id(book_id)
        if not book:
            return False, "Obra não encontrada."
        exemplares = self.exemplar_repo.get_by_book(book_id)
        emprestados = [e for e in exemplares if e.status == "Emprestado"]
        if emprestados:
            return False, "Não é possível excluir: existem exemplares emprestados."
        for ex in exemplares:
            self.exemplar_repo.delete(ex.id)
        self.book_repo.delete(book_id)
        self.log.log(
            action=f"Obra excluída: [{book.codigo}] {book.titulo}",
            module="Acervo",
            user_id=self._current_user_id(),
            username=self._current_username()
        )
        return True, f"Obra '{book.titulo}' excluída."

    def get_book(self, book_id: int) -> Optional[Book]:
        return self.book_repo.get_by_id(book_id)

    def get_all_books(self) -> List[Book]:
        return self.book_repo.get_all()

    def search_books(self, term: str) -> List[Book]:
        return self.book_repo.search(term)

    # ── Exemplares ────────────────────────────────────────────────────────────
    def add_exemplar(self, book_id: int) -> Tuple[bool, str, Optional[Exemplar]]:
        book = self.book_repo.get_by_id(book_id)
        if not book:
            return False, "Obra não encontrada.", None
        ex = self._add_exemplar(book_id, book.codigo)
        self.log.log(
            action=f"Exemplar adicionado: {ex.codigo_exemplar} - {book.titulo}",
            module="Acervo",
            user_id=self._current_user_id(),
            username=self._current_username()
        )
        return True, f"Exemplar {ex.codigo_exemplar} adicionado.", ex

    def _add_exemplar(self, book_id: int, book_codigo: str) -> Exemplar:
        num = self.exemplar_repo.next_numero_for_book(book_id)
        codigo = f"{book_codigo}-{str(num).zfill(2)}"
        ex = Exemplar(book_id=book_id, codigo_exemplar=codigo, status="Disponível")
        return self.exemplar_repo.create(ex)

    def get_exemplares(self, book_id: int) -> List[Exemplar]:
        return self.exemplar_repo.get_by_book(book_id)

    def get_exemplar(self, exemplar_id: int) -> Optional[Exemplar]:
        return self.exemplar_repo.get_by_id(exemplar_id)

    def get_available_exemplares(self, book_id: int) -> List[Exemplar]:
        return self.exemplar_repo.get_available_by_book(book_id)

    def get_all_exemplares(self) -> List[Exemplar]:
        return self.exemplar_repo.get_all()

    def get_stats(self) -> dict:
        status_counts = self.exemplar_repo.count_by_status()
        return {
            "total_obras": self.book_repo.count(),
            "total_exemplares": self.exemplar_repo.count_total(),
            "disponiveis": status_counts.get("Disponível", 0),
            "emprestados": status_counts.get("Emprestado", 0),
            "baixados": status_counts.get("Baixado", 0),
            "danificados": status_counts.get("Danificado", 0),
            "perdidos": status_counts.get("Perdido", 0),
        }
