"""Repositório de usuários do sistema."""
from datetime import datetime
from typing import Optional, List
from .database import DatabaseManager
from ..models.user import User


class UserRepository:
    def __init__(self):
        self.db = DatabaseManager()

    def create(self, user: User) -> User:
        with self.db.get_connection() as conn:
            cur = conn.execute(
                """INSERT INTO users (username, password_hash, full_name, role, active, created_by)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (user.username, user.password_hash, user.full_name,
                 user.role, int(user.active), user.created_by)
            )
            user.id = cur.lastrowid
        return user

    def get_by_id(self, user_id: int) -> Optional[User]:
        with self.db.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE id = ?", (user_id,)
            ).fetchone()
        return self._row_to_user(row) if row else None

    def get_by_username(self, username: str) -> Optional[User]:
        with self.db.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE username = ? AND active = 1", (username,)
            ).fetchone()
        return self._row_to_user(row) if row else None

    def get_all(self) -> List[User]:
        with self.db.get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM users ORDER BY full_name"
            ).fetchall()
        return [self._row_to_user(r) for r in rows]

    def get_active(self) -> List[User]:
        with self.db.get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM users WHERE active = 1 ORDER BY full_name"
            ).fetchall()
        return [self._row_to_user(r) for r in rows]

    def update(self, user: User) -> bool:
        with self.db.get_connection() as conn:
            conn.execute(
                """UPDATE users SET username=?, full_name=?, role=?, active=?
                   WHERE id=?""",
                (user.username, user.full_name, user.role, int(user.active), user.id)
            )
        return True

    def update_password(self, user_id: int, password_hash: str) -> bool:
        with self.db.get_connection() as conn:
            conn.execute(
                "UPDATE users SET password_hash=? WHERE id=?",
                (password_hash, user_id)
            )
        return True

    def deactivate(self, user_id: int) -> bool:
        with self.db.get_connection() as conn:
            conn.execute(
                "UPDATE users SET active=0 WHERE id=?", (user_id,)
            )
        return True

    def count_masters(self) -> int:
        with self.db.get_connection() as conn:
            row = conn.execute(
                "SELECT COUNT(*) FROM users WHERE role='ADMIN_MASTER' AND active=1"
            ).fetchone()
        return row[0] if row else 0

    def _row_to_user(self, row) -> User:
        return User(
            id=row["id"],
            username=row["username"],
            password_hash=row["password_hash"],
            full_name=row["full_name"],
            role=row["role"],
            active=bool(row["active"]),
            created_at=datetime.fromisoformat(row["created_at"]) if row["created_at"] else None,
            created_by=row["created_by"],
        )
