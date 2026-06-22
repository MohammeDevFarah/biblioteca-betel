"""Modelo de empréstimo."""
from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional


@dataclass
class Loan:
    id: Optional[int] = None
    exemplar_id: Optional[int] = None
    borrower_id: Optional[int] = None
    admin_id: Optional[int] = None
    data_retirada: Optional[date] = None
    data_prevista_devolucao: Optional[date] = None
    data_devolucao: Optional[date] = None   # None = ainda emprestado
    status: str = "ativo"                   # ativo | devolvido
    created_at: Optional[datetime] = None
    # campos de join
    book_titulo: str = ""
    book_autor: str = ""
    exemplar_codigo: str = ""
    borrower_nome: str = ""
    borrower_whatsapp: str = ""
    borrower_telefone: str = ""
    borrower_email: str = ""
    admin_nome: str = ""

    @property
    def atrasado(self) -> bool:
        if self.status != "ativo" or self.data_prevista_devolucao is None:
            return False
        return date.today() > self.data_prevista_devolucao
