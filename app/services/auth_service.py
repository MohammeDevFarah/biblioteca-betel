"""Serviço de autenticação com bcrypt."""
import sys
import secrets
import bcrypt
from pathlib import Path
from typing import Optional, Tuple
from ..repositories.user_repository import UserRepository
from ..models.user import User
from .log_service import LogService


def _get_recovery_key_path() -> Path:
    if getattr(sys, "frozen", False):
        base = Path(sys.executable).parent
    else:
        base = Path(__file__).parent.parent.parent
    return base / "database" / "recovery_key.txt"


class AuthService:
    def __init__(self):
        self.user_repo = UserRepository()
        self.log = LogService()
        self._current_user: Optional[User] = None
        self._ensure_default_admin()
        self._ensure_recovery_key()

    # ── Propriedade de sessão ─────────────────────────────────────────────────
    @property
    def current_user(self) -> Optional[User]:
        return self._current_user

    @property
    def is_logged_in(self) -> bool:
        return self._current_user is not None

    @property
    def is_master(self) -> bool:
        return self._current_user is not None and self._current_user.is_master

    # ── Operações de autenticação ─────────────────────────────────────────────
    def login(self, username: str, password: str) -> Tuple[bool, str]:
        user = self.user_repo.get_by_username(username.strip())
        if not user:
            return False, "Usuário não encontrado."
        if not user.active:
            return False, "Conta desativada. Contate o administrador."
        if not bcrypt.checkpw(password.encode(), user.password_hash.encode()):
            return False, "Senha incorreta."
        self._current_user = user
        self.log.log(
            action="Login realizado",
            module="Auth",
            user_id=user.id,
            username=user.username
        )
        return True, "Login realizado com sucesso."

    def logout(self):
        if self._current_user:
            self.log.log(
                action="Logout",
                module="Auth",
                user_id=self._current_user.id,
                username=self._current_user.username
            )
        self._current_user = None

    # ── Gestão de usuários (somente ADMIN_MASTER) ─────────────────────────────
    def create_user(self, username: str, password: str, full_name: str,
                    role: str = "ADMIN") -> Tuple[bool, str]:
        if not self.is_master:
            return False, "Permissão negada. Apenas Admin Master pode criar usuários."
        if self.user_repo.get_by_username(username):
            return False, f"Nome de usuário '{username}' já está em uso."
        pwd_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        user = User(
            username=username.strip(),
            password_hash=pwd_hash,
            full_name=full_name.strip(),
            role=role,
            created_by=self._current_user.id if self._current_user else None
        )
        user = self.user_repo.create(user)
        self.log.log(
            action=f"Criação de administrador: {username} ({role})",
            module="Usuários",
            user_id=self._current_user.id if self._current_user else None,
            username=self._current_user.username if self._current_user else ""
        )
        return True, f"Administrador '{full_name}' criado com sucesso."

    def change_password(self, user_id: int, new_password: str) -> Tuple[bool, str]:
        if not self.is_master and (self._current_user and self._current_user.id != user_id):
            return False, "Permissão negada."
        pwd_hash = bcrypt.hashpw(new_password.encode(), bcrypt.gensalt()).decode()
        self.user_repo.update_password(user_id, pwd_hash)
        self.log.log(
            action=f"Senha alterada para usuário ID {user_id}",
            module="Usuários",
            user_id=self._current_user.id if self._current_user else None,
            username=self._current_user.username if self._current_user else ""
        )
        return True, "Senha alterada com sucesso."

    def deactivate_user(self, user_id: int) -> Tuple[bool, str]:
        if not self.is_master:
            return False, "Permissão negada."
        if self._current_user and self._current_user.id == user_id:
            return False, "Não é possível desativar o próprio usuário."
        user = self.user_repo.get_by_id(user_id)
        if not user:
            return False, "Usuário não encontrado."
        if user.role == "ADMIN_MASTER" and self.user_repo.count_masters() <= 1:
            return False, "Não é possível desativar o único Admin Master."
        self.user_repo.deactivate(user_id)
        self.log.log(
            action=f"Desativação de administrador: {user.username}",
            module="Usuários",
            user_id=self._current_user.id,
            username=self._current_user.username
        )
        return True, f"Administrador '{user.full_name}' desativado."

    def get_all_users(self):
        return self.user_repo.get_all()

    def get_recovery_key_path(self) -> str:
        return str(_get_recovery_key_path())

    def emergency_reset_password(self, username: str, recovery_key: str,
                                  new_password: str) -> Tuple[bool, str]:
        """Redefine a senha de um Admin Master usando a chave de recuperação."""
        key_path = _get_recovery_key_path()
        if not key_path.exists():
            return False, "Arquivo de chave de recuperação não encontrado."

        stored_key = key_path.read_text(encoding="utf-8").strip()
        if recovery_key.strip() != stored_key:
            return False, "Chave de recuperação incorreta."

        user = self.user_repo.get_by_username(username)
        if not user:
            return False, "Usuário não encontrado."
        if user.role != "ADMIN_MASTER":
            return False, "A recuperação de emergência é exclusiva para Administradores Master."

        from ..utils.validators import validate_password
        ok, msg = validate_password(new_password)
        if not ok:
            return False, msg

        pwd_hash = bcrypt.hashpw(new_password.encode(), bcrypt.gensalt()).decode()
        self.user_repo.update_password(user.id, pwd_hash)
        self.log.log(
            action=f"Senha redefinida via recuperação de emergência: {username}",
            module="Auth",
            user_id=user.id,
            username=username
        )
        return True, "Senha redefinida com sucesso. Faça login com a nova senha."

    # ── Setup inicial ─────────────────────────────────────────────────────────
    def _ensure_default_admin(self):
        """Cria o Admin Master padrão se não houver nenhum usuário."""
        users = self.user_repo.get_all()
        if not users:
            pwd_hash = bcrypt.hashpw(b"admin123", bcrypt.gensalt()).decode()
            user = User(
                username="admin",
                password_hash=pwd_hash,
                full_name="Administrador Master",
                role="ADMIN_MASTER",
            )
            self.user_repo.create(user)

    def _ensure_recovery_key(self):
        """Gera a chave de recuperação de emergência se ainda não existir."""
        key_path = _get_recovery_key_path()
        if not key_path.exists():
            key_path.parent.mkdir(parents=True, exist_ok=True)
            key_path.write_text(secrets.token_urlsafe(32), encoding="utf-8")
