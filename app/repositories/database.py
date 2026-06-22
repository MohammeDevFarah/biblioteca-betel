"""
Gerenciador central do banco de dados SQLite.
Cria todas as tabelas na primeira execução e provê conexões thread-safe.
"""
import sqlite3
import sys
import shutil
import threading
from pathlib import Path


def _resolve_db_path() -> Path:
    """Retorna o caminho persistente do banco, mesmo rodando como .exe empacotado."""
    if getattr(sys, "frozen", False):
        # Rodando como exe PyInstaller: usa pasta ao lado do executável
        base = Path(sys.executable).parent
        db_path = base / "database" / "biblioteca.db"
        if not db_path.exists():
            # Copia o banco inicial embutido no pacote (sys._MEIPASS)
            bundled = Path(sys._MEIPASS) / "database" / "biblioteca.db"
            db_path.parent.mkdir(parents=True, exist_ok=True)
            if bundled.exists():
                shutil.copy2(bundled, db_path)
        return db_path
    # Desenvolvimento: pasta raiz do projeto
    return Path(__file__).parent.parent.parent / "database" / "biblioteca.db"


DB_PATH = _resolve_db_path()


class DatabaseManager:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._initialized = False
            return cls._instance

    def __init__(self):
        if self._initialized:
            return
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        self._db_path = str(DB_PATH)
        self._create_tables()
        self._initialized = True

    def get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._db_path, timeout=30)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")
        return conn

    def _create_tables(self):
        with self.get_connection() as conn:
            conn.executescript("""
                -- Usuários do sistema (administradores)
                CREATE TABLE IF NOT EXISTS users (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    username    TEXT    NOT NULL UNIQUE,
                    password_hash TEXT  NOT NULL,
                    full_name   TEXT    NOT NULL,
                    role        TEXT    NOT NULL DEFAULT 'ADMIN',
                    active      INTEGER NOT NULL DEFAULT 1,
                    created_at  TEXT    NOT NULL DEFAULT (datetime('now','localtime')),
                    created_by  INTEGER REFERENCES users(id)
                );

                -- Obras (títulos de livros)
                CREATE TABLE IF NOT EXISTS books (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    codigo      TEXT    NOT NULL UNIQUE,
                    titulo      TEXT    NOT NULL,
                    autor       TEXT    NOT NULL,
                    editora     TEXT    NOT NULL DEFAULT '',
                    ano         TEXT    NOT NULL DEFAULT '',
                    genero      TEXT    NOT NULL DEFAULT '',
                    tema_livre  TEXT    NOT NULL DEFAULT '',
                    observacoes TEXT    NOT NULL DEFAULT '',
                    created_at  TEXT    NOT NULL DEFAULT (datetime('now','localtime')),
                    updated_at  TEXT    NOT NULL DEFAULT (datetime('now','localtime')),
                    created_by  INTEGER REFERENCES users(id)
                );

                -- Exemplares físicos de obras
                CREATE TABLE IF NOT EXISTS exemplares (
                    id              INTEGER PRIMARY KEY AUTOINCREMENT,
                    book_id         INTEGER NOT NULL REFERENCES books(id),
                    codigo_exemplar TEXT    NOT NULL UNIQUE,
                    status          TEXT    NOT NULL DEFAULT 'Disponível',
                    created_at      TEXT    NOT NULL DEFAULT (datetime('now','localtime')),
                    updated_at      TEXT    NOT NULL DEFAULT (datetime('now','localtime'))
                );

                -- Membros/usuários que tomam empréstimos
                CREATE TABLE IF NOT EXISTS borrowers (
                    id            INTEGER PRIMARY KEY AUTOINCREMENT,
                    nome          TEXT    NOT NULL,
                    email         TEXT    NOT NULL DEFAULT '',
                    whatsapp      TEXT    NOT NULL DEFAULT '',
                    telefone      TEXT    NOT NULL DEFAULT '',
                    data_cadastro TEXT    NOT NULL DEFAULT (date('now','localtime')),
                    active        INTEGER NOT NULL DEFAULT 1,
                    created_at    TEXT    NOT NULL DEFAULT (datetime('now','localtime'))
                );

                -- Empréstimos
                CREATE TABLE IF NOT EXISTS loans (
                    id                      INTEGER PRIMARY KEY AUTOINCREMENT,
                    exemplar_id             INTEGER NOT NULL REFERENCES exemplares(id),
                    borrower_id             INTEGER NOT NULL REFERENCES borrowers(id),
                    admin_id                INTEGER REFERENCES users(id),
                    data_retirada           TEXT    NOT NULL,
                    data_prevista_devolucao TEXT    NOT NULL,
                    data_devolucao          TEXT,
                    status                  TEXT    NOT NULL DEFAULT 'ativo',
                    created_at              TEXT    NOT NULL DEFAULT (datetime('now','localtime'))
                );

                -- Baixas de exemplares
                CREATE TABLE IF NOT EXISTS baixas (
                    id            INTEGER PRIMARY KEY AUTOINCREMENT,
                    exemplar_id   INTEGER NOT NULL REFERENCES exemplares(id),
                    motivo        TEXT    NOT NULL,
                    observacao    TEXT    NOT NULL DEFAULT '',
                    data          TEXT    NOT NULL,
                    responsavel_id INTEGER REFERENCES users(id),
                    created_at    TEXT    NOT NULL DEFAULT (datetime('now','localtime'))
                );

                -- Log de auditoria
                CREATE TABLE IF NOT EXISTS audit_logs (
                    id         INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp  TEXT    NOT NULL DEFAULT (datetime('now','localtime')),
                    user_id    INTEGER REFERENCES users(id),
                    username   TEXT    NOT NULL DEFAULT '',
                    action     TEXT    NOT NULL,
                    details    TEXT    NOT NULL DEFAULT '',
                    module     TEXT    NOT NULL DEFAULT ''
                );

                -- Índices para performance
                CREATE INDEX IF NOT EXISTS idx_books_titulo  ON books(titulo);
                CREATE INDEX IF NOT EXISTS idx_books_autor   ON books(autor);
                CREATE INDEX IF NOT EXISTS idx_books_codigo  ON books(codigo);
                CREATE INDEX IF NOT EXISTS idx_loans_status  ON loans(status);
                CREATE INDEX IF NOT EXISTS idx_loans_borrower ON loans(borrower_id);
                CREATE INDEX IF NOT EXISTS idx_exemplares_book ON exemplares(book_id);
                CREATE INDEX IF NOT EXISTS idx_exemplares_status ON exemplares(status);
            """)
