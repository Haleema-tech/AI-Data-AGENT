from app.sql_utils import suggest_charts


def test_line_chart_with_time_series():
    cols = ["month", "category", "revenue"]
    rows = [
        ["2024-01", "A", 10.0],
        ["2024-02", "A", 12.0],
        ["2024-01", "B", 5.0],
    ]
    charts = suggest_charts(cols, rows)
    assert any(c["type"] == "line" for c in charts)


def test_histogram_numeric_only():
    cols = ["value"]
    rows = [[1.0], [2.0], [3.0], [4.0]]
    charts = suggest_charts(cols, rows)
    assert any(c["type"] == "histogram" for c in charts)


