"""Modelo de exemplar físico de uma obra."""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


STATUS_LIST = ["Disponível", "Emprestado", "Baixado", "Danificado", "Perdido"]


@dataclass
class Exemplar:
    id: Optional[int] = None
    book_id: Optional[int] = None
    codigo_exemplar: str = ""    # ex: "001-01" (codigo_obra-numero)
    status: str = "Disponível"
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    # campos de join (não persistidos diretamente)
    book_titulo: str = ""
    book_autor: str = ""
    book_codigo: str = ""
