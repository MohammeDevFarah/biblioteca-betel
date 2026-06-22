"""Formatadores de dados para exibição."""
import re
from datetime import date, datetime
from typing import Optional


def format_date(d: Optional[date], default: str = "-") -> str:
    if d is None:
        return default
    return d.strftime("%d/%m/%Y")


def format_datetime(dt: Optional[datetime], default: str = "-") -> str:
    if dt is None:
        return default
    return dt.strftime("%d/%m/%Y %H:%M")


def format_phone(phone: str) -> str:
    """Formata número de telefone/WhatsApp para exibição."""
    if not phone:
        return ""
    digits = re.sub(r"\D", "", phone)
    if len(digits) == 11:
        return f"({digits[:2]}) {digits[2:7]}-{digits[7:]}"
    if len(digits) == 10:
        return f"({digits[:2]}) {digits[2:6]}-{digits[6:]}"
    return phone


def truncate(text: str, max_len: int = 40) -> str:
    if len(text) <= max_len:
        return text
    return text[:max_len - 3] + "..."
