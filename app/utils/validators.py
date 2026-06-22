"""Validadores de dados de entrada."""
import re
from typing import Tuple


def validate_required(value: str, field_name: str) -> Tuple[bool, str]:
    if not value or not value.strip():
        return False, f"O campo '{field_name}' é obrigatório."
    return True, ""


def validate_email(email: str) -> Tuple[bool, str]:
    if not email or not email.strip():
        return True, ""   # e-mail é opcional em alguns fluxos
    pattern = r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
    if not re.match(pattern, email.strip()):
        return False, "E-mail inválido. Ex: usuario@dominio.com"
    return True, ""


def validate_phone(phone: str, field_name: str = "Telefone") -> Tuple[bool, str]:
    if not phone or not phone.strip():
        return True, ""   # pode ser vazio
    digits = re.sub(r"\D", "", phone)
    if len(digits) < 8 or len(digits) > 15:
        return False, f"{field_name} inválido. Use apenas números (8-15 dígitos)."
    return True, ""


def validate_year(year: str) -> Tuple[bool, str]:
    if not year or not year.strip():
        return True, ""
    if not re.match(r"^\d{4}$", year.strip()):
        return False, "Ano deve conter 4 dígitos. Ex: 2023"
    y = int(year.strip())
    if y < 1400 or y > 2100:
        return False, "Ano fora do intervalo válido (1400–2100)."
    return True, ""


def validate_password(password: str) -> Tuple[bool, str]:
    if len(password) < 6:
        return False, "A senha deve ter pelo menos 6 caracteres."
    return True, ""
