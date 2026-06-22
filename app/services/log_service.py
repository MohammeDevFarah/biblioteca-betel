"""
Serviço de log de auditoria.
Grava no banco de dados E em arquivo de log diário.
"""
import logging
import os
from datetime import datetime
from pathlib import Path
from ..repositories.database import DatabaseManager


LOGS_DIR = Path(__file__).parent.parent.parent / "logs"


class LogService:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self.db = DatabaseManager()
        LOGS_DIR.mkdir(parents=True, exist_ok=True)
        self._setup_file_logger()
        self._initialized = True

    def _setup_file_logger(self):
        self._logger = logging.getLogger("biblioteca_betel")
        self._logger.setLevel(logging.INFO)
        if not self._logger.handlers:
            self._add_handler()

    def _add_handler(self):
        log_file = LOGS_DIR / f"{datetime.now().strftime('%Y-%m-%d')}.log"
        handler = logging.FileHandler(log_file, encoding="utf-8")
        handler.setFormatter(logging.Formatter(
            "%(asctime)s | %(levelname)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        ))
        self._logger.addHandler(handler)

    def _refresh_handler(self):
        """Troca o arquivo de log se o dia mudou."""
        today_file = LOGS_DIR / f"{datetime.now().strftime('%Y-%m-%d')}.log"
        if self._logger.handlers:
            current = getattr(self._logger.handlers[0], "baseFilename", "")
            if str(today_file) != current:
                for h in self._logger.handlers[:]:
                    h.close()
                    self._logger.removeHandler(h)
                self._add_handler()

    def log(self, action: str, details: str = "", module: str = "",
            user_id: int = None, username: str = ""):
        self._refresh_handler()
        msg = f"[{module}] [{username or 'sistema'}] {action}"
        if details:
            msg += f" | {details}"
        self._logger.info(msg)
        try:
            with self.db.get_connection() as conn:
                conn.execute(
                    """INSERT INTO audit_logs (user_id, username, action, details, module)
                       VALUES (?, ?, ?, ?, ?)""",
                    (user_id, username or "", action, details, module)
                )
        except Exception as exc:
            self._logger.error(f"Erro ao salvar log no DB: {exc}")

    def get_recent(self, limit: int = 100) -> list:
        with self.db.get_connection() as conn:
            rows = conn.execute(
                """SELECT * FROM audit_logs ORDER BY timestamp DESC LIMIT ?""",
                (limit,)
            ).fetchall()
        return [dict(r) for r in rows]
