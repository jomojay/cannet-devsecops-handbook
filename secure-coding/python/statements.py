"""A05 Injection: transaction search (handbook chapter 06)."""
import sqlite3


def make_db() -> sqlite3.Connection:
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE txn (id INTEGER, account TEXT, narration TEXT, amount INTEGER)")
    db.executemany("INSERT INTO txn VALUES (?, ?, ?, ?)", [
        (1, "0011223344", "POS Ikeja", 450000),
        (2, "0011223344", "Transfer to Ada", 2000000),
        (3, "0099887766", "Salary", 85000000),   # another customer's account
    ])
    return db


def search_vulnerable(db, account: str, q: str):
    # VULNERABLE: user input glued into SQL
    sql = f"SELECT id, narration, amount FROM txn WHERE account = '{account}' AND narration LIKE '%{q}%'"
    return db.execute(sql).fetchall()


def search_fixed(db, account: str, q: str):
    # FIXED: parameters are sent separately from the SQL text
    return db.execute(
        "SELECT id, narration, amount FROM txn WHERE account = ? AND narration LIKE ?",
        (account, f"%{q}%"),
    ).fetchall()
