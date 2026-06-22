"""Modelo de baixa de exemplar."""
from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional


MOTIVOS_BAIXA = ["Perdido", "Danificado", "Doado", "Extraviado", "Outro"]


@dataclass
class Baixa:
    id: Optional[int] = None
    exemplar_id: Optional[int] = None
    motivo: str = ""
    observacao: str = ""
    data: Optional[date] = None
    responsavel_id: Optional[int] = None
    created_at: Optional[datetime] = None
    # campos de join
    exemplar_codigo: str = ""
    book_titulo: str = ""
    responsavel_nome: str = ""
