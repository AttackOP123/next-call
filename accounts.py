"""Small account store: salted password hashes and each user's notes in SQLite."""
import hashlib
import hmac
import json
import os
import sqlite3

DB = os.environ.get("NEXTCALL_DB", "nextcall.db")


def _db():
    con = sqlite3.connect(DB, timeout=10)
    con.execute("CREATE TABLE IF NOT EXISTS users(name TEXT PRIMARY KEY, salt BLOB, hash BLOB, data TEXT)")
    return con


def _hash(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600_000)


def register(name, password):
    if len(name) < 3 or len(password) < 8:
        return False
    salt = os.urandom(16)
    try:
        with _db() as con:
            con.execute("INSERT INTO users VALUES(?,?,?,?)", (name, salt, _hash(password, salt), "{}"))
        return True
    except sqlite3.IntegrityError:
        return False


def login(name, password):
    """Return the user's saved data, or None if the details are wrong."""
    with _db() as con:
        row = con.execute("SELECT salt, hash, data FROM users WHERE name=?", (name,)).fetchone()
    if row and hmac.compare_digest(row[1], _hash(password, row[0])):
        return json.loads(row[2])
    return None


def save(name, history, promises):
    with _db() as con:
        con.execute("UPDATE users SET data=? WHERE name=?",
                    (json.dumps({"history": history, "promises": promises}), name))


def delete(name):
    with _db() as con:
        con.execute("DELETE FROM users WHERE name=?", (name,))
