"""Modelo de obra (título de livro)."""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


GENEROS = [
    "Teologia Sistemática",
    "Teologia Bíblica",
    "Teologia Histórica",
    "Teologia Prática",
    "Comentário Bíblico",
    "Biografia",
    "História da Igreja",
    "Apologética",
    "Devocional",
    "Doutrina",
    "Outro Tema",
]


@dataclass
class Book:
    id: Optional[int] = None
    codigo: str = ""
    titulo: str = ""
    autor: str = ""
    editora: str = ""
    ano: str = ""
    genero: str = ""
    tema_livre: str = ""         # preenchido quando genero == "Outro Tema"
    observacoes: str = ""
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    created_by: Optional[int] = None

    @property
    def genero_display(self) -> str:
        if self.genero == "Outro Tema" and self.tema_livre:
            return self.tema_livre
        return self.genero
