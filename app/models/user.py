"""Modelo de usuário do sistema (administradores)."""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class User:
    id: Optional[int] = None
    username: str = ""
    password_hash: str = ""
    full_name: str = ""
    role: str = "ADMIN"          # ADMIN_MASTER | ADMIN
    active: bool = True
    created_at: Optional[datetime] = None
    created_by: Optional[int] = None

    @property
    def is_master(self) -> bool:
        return self.role == "ADMIN_MASTER"

    @property
    def role_display(self) -> str:
        return "Admin Master" if self.is_master else "Admin"
