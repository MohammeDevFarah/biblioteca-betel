"""Serviço de gestão de membros da biblioteca."""
from typing import List, Optional, Tuple
from ..repositories.borrower_repository import BorrowerRepository
from ..models.borrower import Borrower
from .log_service import LogService


class BorrowerService:
    def __init__(self, auth_service=None):
        self.repo = BorrowerRepository()
        self.log = LogService()
        self.auth = auth_service

    def _uid(self):
        return self.auth.current_user.id if self.auth and self.auth.current_user else None

    def _uname(self):
        return self.auth.current_user.username if self.auth and self.auth.current_user else ""

    def create(self, borrower: Borrower) -> Tuple[bool, str, Optional[Borrower]]:
        created = self.repo.create(borrower)
        self.log.log(
            action=f"Membro cadastrado: {created.nome}",
            module="Membros",
            user_id=self._uid(),
            username=self._uname()
        )
        return True, f"Membro '{created.nome}' cadastrado.", created

    def update(self, borrower: Borrower) -> Tuple[bool, str]:
        self.repo.update(borrower)
        self.log.log(
            action=f"Membro alterado: {borrower.nome}",
            module="Membros",
            user_id=self._uid(),
            username=self._uname()
        )
        return True, "Membro atualizado com sucesso."

    def deactivate(self, borrower_id: int) -> Tuple[bool, str]:
        borrower = self.repo.get_by_id(borrower_id)
        if not borrower:
            return False, "Membro não encontrado."
        self.repo.deactivate(borrower_id)
        self.log.log(
            action=f"Membro desativado: {borrower.nome}",
            module="Membros",
            user_id=self._uid(),
            username=self._uname()
        )
        return True, f"Membro '{borrower.nome}' desativado."

    def get(self, borrower_id: int) -> Optional[Borrower]:
        return self.repo.get_by_id(borrower_id)

    def get_all(self) -> List[Borrower]:
        return self.repo.get_all()

    def search(self, term: str) -> List[Borrower]:
        return self.repo.search(term)

    def count(self) -> int:
        return self.repo.count()
