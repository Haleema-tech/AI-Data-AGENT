from app.sql_utils import sanitize_sql


def test_sanitize_select_ok():
    assert sanitize_sql("SELECT 1") == "SELECT 1"


def test_sanitize_cte_ok():
    q = "WITH t AS (SELECT 1 as a) SELECT * FROM t"
    assert sanitize_sql(q) == q


def test_block_dml():
    for bad in [
        "DELETE FROM x",
        "INSERT INTO x(a) VALUES(1)",
        "UPDATE x SET a=1",
        "DROP TABLE x",
        "ALTER TABLE x ADD y INT",
    ]:
        try:
            sanitize_sql(bad)
            assert False, f"should block: {bad}"
        except ValueError:
            pass


