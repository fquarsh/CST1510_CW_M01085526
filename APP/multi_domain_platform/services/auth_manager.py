from __future__ import annotations

import hashlib
from dataclasses import dataclass

try:
    import bcrypt  # type: ignore
except Exception:  # pragma: no cover
    bcrypt = None

from services.database_manager import DatabaseManager


class PasswordHasher:
    """Bcrypt if available, otherwise SHA256 (for classroom/offline environments)."""

    def hash_password(self, plain: str) -> str:
        if bcrypt:
            salt = bcrypt.gensalt()
            hashed = bcrypt.hashpw(plain.encode("utf-8"), salt)
            return hashed.decode("utf-8")
        return hashlib.sha256(plain.encode("utf-8")).hexdigest()

    def check_password(self, plain: str, hashed: str) -> bool:
        if bcrypt:
            try:
                return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
            except Exception:
                return False
        return hashlib.sha256(plain.encode("utf-8")).hexdigest() == hashed


@dataclass
class AuthResult:
    ok: bool
    username: str | None = None
    role: str | None = None
    error: str | None = None


class AuthManager:
    """Authentication + registration service."""

    def __init__(self, db: DatabaseManager):
        self._db = db
        self._hasher = PasswordHasher()

    @property
    def hasher(self) -> PasswordHasher:
        return self._hasher

    def register_user(self, username: str, password: str, role: str) -> AuthResult:
        username = (username or "").strip()
        role = (role or "user").strip()
        if not username or not password:
            return AuthResult(ok=False, error="Please provide username and password.")

        existing = self._db.fetch_one("SELECT id FROM users WHERE username = ?", (username,))
        if existing:
            return AuthResult(ok=False, error="Username already exists.")

        pw_hash = self._hasher.hash_password(password)
        self._db.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            (username, pw_hash, role),
        )
        return AuthResult(ok=True, username=username, role=role)

    def login_user(self, username: str, password: str) -> AuthResult:
        username = (username or "").strip()
        if not username or not password:
            return AuthResult(ok=False, error="Please provide username and password.")

        row = self._db.fetch_one(
            "SELECT username, password_hash, role FROM users WHERE username = ?",
            (username,),
        )
        if not row:
            return AuthResult(ok=False, error="Invalid username or password.")

        if not self._hasher.check_password(password, row["password_hash"]):
            return AuthResult(ok=False, error="Invalid username or password.")

        return AuthResult(ok=True, username=row["username"], role=row.get("role") or "user")

    def ensure_default_admin(self) -> None:
        """Create a default admin account if the users table is empty.

        username: admin
        password: admin123
        role: admin

        (You can delete this later and register your own accounts.)
        """
        row = self._db.fetch_one("SELECT COUNT(*) AS c FROM users")
        if row and int(row["c"]) == 0:
            self.register_user("admin", "admin123", "admin")
