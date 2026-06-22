"""Serviço de backup do banco de dados SQLite."""
import shutil
from datetime import datetime
from pathlib import Path
from typing import Tuple
from ..repositories.database import DatabaseManager, DB_PATH
from .log_service import LogService


BACKUPS_DIR = Path(__file__).parent.parent.parent / "backups"


class BackupService:
    def __init__(self, auth_service=None):
        self.db = DatabaseManager()
        self.log = LogService()
        self.auth = auth_service
        BACKUPS_DIR.mkdir(parents=True, exist_ok=True)

    def create_backup(self) -> Tuple[bool, str]:
        if not DB_PATH.exists():
            return False, "Banco de dados não encontrado."
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        dest = BACKUPS_DIR / f"backup_{stamp}.db"
        try:
            shutil.copy2(str(DB_PATH), str(dest))
            uid = self.auth.current_user.id if self.auth and self.auth.current_user else None
            uname = self.auth.current_user.username if self.auth and self.auth.current_user else ""
            self.log.log(
                action=f"Backup criado: {dest.name}",
                module="Backup",
                user_id=uid,
                username=uname
            )
            return True, f"Backup salvo em:\n{dest}"
        except Exception as exc:
            return False, f"Erro ao criar backup: {exc}"

    def list_backups(self) -> list:
        files = sorted(BACKUPS_DIR.glob("backup_*.db"), reverse=True)
        result = []
        for f in files:
            size_kb = f.stat().st_size / 1024
            result.append({
                "name": f.name,
                "path": str(f),
                "size": f"{size_kb:.1f} KB",
                "modified": datetime.fromtimestamp(f.stat().st_mtime).strftime("%d/%m/%Y %H:%M"),
            })
        return result
