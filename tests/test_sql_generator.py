import os
import sqlite3
import sys
import types
from pathlib import Path

import pytest

os.environ.setdefault("GROQ_API_KEY", "test")
sys.path.insert(0, str(Path(__file__).parent.parent))
import sql_generator as g


class FakeLLM:
    def __init__(self, *replies):
        self.replies, self.prompts = list(replies), []

    def invoke(self, messages):
        self.prompts.append(messages[1][1])
        return types.SimpleNamespace(content=self.replies.pop(0))


@pytest.fixture
def db(tmp_path):
    path = tmp_path / "shop data.db"
    c = sqlite3.connect(path)
    c.execute("CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT)")
    c.execute("INSERT INTO customers VALUES (1, 'Asha')")
    c.commit()
    c.close()
    return str(path)


def ask(monkeypatch, db, *replies):
    fake = FakeLLM(*replies)
    monkeypatch.setattr(g, "llm", fake)
    return g.generate_sql_with_correction("names?", "schema", db), fake


def test_retry_shows_the_model_its_failed_sql_and_the_error(monkeypatch, db):
    r, fake = ask(monkeypatch, db, "SELECT nme FROM customers", "```sql\nSELECT name FROM customers\n```")
    assert r["success"] and r["attempts"] == 2 and r["result"]["rows"] == [("Asha",)]
    assert "SELECT nme FROM customers" in fake.prompts[1] and "no such column" in fake.prompts[1]


def test_gives_up_after_three_attempts(monkeypatch, db):
    r, fake = ask(monkeypatch, db, *["SELECT nope FROM customers"] * 3)
    assert not r["success"] and r["attempts"] == 3 and len(fake.prompts) == 3


@pytest.mark.parametrize("sql", ["REPLACE INTO customers VALUES (1,'x')", "VACUUM INTO 'copy.db'", "DROP TABLE customers", ""])
def test_non_read_statements_are_blocked(monkeypatch, db, sql):
    r, _ = ask(monkeypatch, db, sql)
    assert r["error"] == "Unsafe query blocked."


def test_write_hidden_behind_with_is_refused_by_sqlite(db):
    ok, err = g.execute_sql("WITH x AS (SELECT 1) DELETE FROM customers", db)
    assert not ok and "readonly" in err


def test_words_inside_text_do_not_block_a_query(monkeypatch, db):
    r, _ = ask(monkeypatch, db, "WITH t AS (SELECT 'please update' AS s) SELECT s FROM t")
    assert r["success"]
