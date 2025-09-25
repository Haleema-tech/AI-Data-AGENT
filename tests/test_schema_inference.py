import pytest

from app.data_cleaning import dedupe_column_names, detect_column_kinds


def test_dedupe_and_normalize():
    cols = [" Id ", "id", "Order Date", None, "order_date"]
    normalized, mapping = dedupe_column_names(cols)
    assert normalized[0] == "id"
    assert normalized[1].startswith("id_")
    assert "order_date" in normalized
    assert len(set(normalized)) == len(normalized)


def test_detect_kinds():
    columns = ["date", "category", "revenue"]
    rows = [
        ["2024-01-01", "A", 10.0],
        ["2024-01-02", "B", 5.0],
        ["2024-01-03", "A", 7.0],
    ]
    kinds = detect_column_kinds(columns, rows)
    assert kinds["date"] == "date"
    assert kinds["revenue"] == "numeric"
    assert kinds["category"] == "categorical"


