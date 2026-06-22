"""Modelo de usuário/membro que pode tomar empréstimos."""
from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional


@dataclass
class Borrower:
    id: Optional[int] = None
    nome: str = ""
    email: str = ""
    whatsapp: str = ""
    telefone: str = ""
    data_cadastro: Optional[date] = None
    active: bool = True
    created_at: Optional[datetime] = None
