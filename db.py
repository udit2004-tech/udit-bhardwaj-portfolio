"""Small database layer for the portfolio.

SQLite is the default and fully tested path. If DATABASE_URL starts with
mysql:// the same queries run on MySQL through PyMySQL (imported lazily, so
SQLite-only installs never need it). Queries are written once with "?"
placeholders and converted to "%s" for MySQL. All values are always passed
as parameters - never string-formatted into SQL - so this stays safe from
SQL injection on both engines.

NOTE: the MySQL path is implemented but was not live-tested without a MySQL
server; test it on your host before relying on it (see README).
"""

import sqlite3
from pathlib import Path
from urllib.parse import unquote, urlparse


class Database:
    def __init__(self, sqlite_path, database_url=""):
        self.sqlite_path = sqlite_path
        self.database_url = database_url or ""
        self.is_mysql = self.database_url.startswith("mysql://")

    # -- connection ---------------------------------------------------------
    def connect(self):
        if self.is_mysql:
            import pymysql  # lazy: only needed for MySQL deployments
            from pymysql.cursors import DictCursor

            parsed = urlparse(self.database_url)
            return pymysql.connect(
                host=parsed.hostname or "localhost",
                port=parsed.port or 3306,
                user=unquote(parsed.username or ""),
                password=unquote(parsed.password or ""),
                database=(parsed.path or "/").lstrip("/"),
                charset="utf8mb4",
                cursorclass=DictCursor,
                autocommit=False,
            )
        path = Path(self.sqlite_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(path)
        connection.row_factory = sqlite3.Row
        return connection

    def _sql(self, query):
        return query.replace("?", "%s") if self.is_mysql else query

    # -- query helpers ------------------------------------------------------
    def execute(self, query, params=()):
        """Run a write query, commit, and return the new row id (if any)."""
        connection = self.connect()
        try:
            cursor = connection.cursor()
            cursor.execute(self._sql(query), tuple(params))
            connection.commit()
            return cursor.lastrowid
        finally:
            connection.close()

    def fetchall(self, query, params=()):
        connection = self.connect()
        try:
            cursor = connection.cursor()
            cursor.execute(self._sql(query), tuple(params))
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        finally:
            connection.close()

    def fetchone(self, query, params=()):
        rows = self.fetchall(query, params)
        return rows[0] if rows else None

    def ping(self):
        self.fetchone("SELECT 1 AS ok")
        return True

    # -- schema -------------------------------------------------------------
    def init_schema(self):
        auto_id = (
            "INT AUTO_INCREMENT PRIMARY KEY"
            if self.is_mysql
            else "INTEGER PRIMARY KEY AUTOINCREMENT"
        )
        # MySQL cannot index a plain TEXT column, so keys use VARCHAR there.
        key_type = "VARCHAR(191)" if self.is_mysql else "TEXT"
        statements = [
            f"""
            CREATE TABLE IF NOT EXISTS contact_messages (
                id {auto_id},
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                subject TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """,
            f"""
            CREATE TABLE IF NOT EXISTS inquiries (
                id {auto_id},
                reference {key_type} NOT NULL UNIQUE,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                business TEXT,
                project_type TEXT NOT NULL,
                description TEXT NOT NULL,
                budget TEXT,
                features TEXT,
                deadline TEXT,
                reference_url TEXT,
                status TEXT NOT NULL DEFAULT 'New',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """,
            f"""
            CREATE TABLE IF NOT EXISTS settings (
                setting_key {key_type} PRIMARY KEY,
                setting_value TEXT NOT NULL
            )
            """,
            f"""
            CREATE TABLE IF NOT EXISTS blog_posts (
                id {auto_id},
                slug {key_type} NOT NULL UNIQUE,
                title TEXT NOT NULL,
                category TEXT NOT NULL,
                excerpt TEXT,
                body TEXT NOT NULL,
                tags TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """,
        ]
        connection = self.connect()
        try:
            cursor = connection.cursor()
            for statement in statements:
                cursor.execute(statement)
            connection.commit()
        finally:
            connection.close()
