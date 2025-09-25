from __future__ import annotations

import asyncio
import re
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple, Union

from sqlalchemy import text
from sqlalchemy.engine import Engine, Result
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncEngine

from .data_cleaning import clean_rows, dedupe_column_names, detect_column_kinds
from .schema_inference import TableMetadata, introspect_schema, introspect_schema_async


DDL_DML_BLOCKLIST = {
    "drop",
    "truncate",
    "alter",
    "delete",
    "insert",
    "update",
    "create",
    "grant",
    "revoke",
    "merge",
}


def sanitize_sql(sql: str, allow_write: bool = False) -> str:
    """Reject non-SELECT statements unless explicitly allowed.

    Returns a normalized SQL (trimmed). Raises ValueError if not safe.
    """
    normalized = sql.strip().rstrip(";")
    head = normalized.lower()
    if not allow_write:
        if not head.startswith("select") and not head.startswith("with"):
            raise ValueError("Only SELECT/CTE queries are allowed.")
        tokens = re.findall(r"\b([a-zA-Z]+)\b", head)
        for t in tokens:
            if t in DDL_DML_BLOCKLIST:
                raise ValueError(f"Forbidden keyword in SQL: {t}")
    return normalized


async def execute_safe_sql(
    conn: AsyncConnection,
    sql: str,
    params: Optional[Dict[str, Any]] = None,
    *,
    max_rows: int = 1000,
    timeout_seconds: int = 30,
) -> Tuple[List[str], List[List[Any]]]:
    """Execute a read-only SQL query safely with a timeout and row limit."""
    sanitized = sanitize_sql(sql)

    async def _run() -> Tuple[List[str], List[List[Any]]]:
        result: Result = await conn.execute(text(sanitized), params or {})
        rows = result.fetchall()
        columns = [c for c in result.keys()]
        # Enforce row limit in memory as an extra guard
        rows_list = [list(r) for r in rows[: max_rows if max_rows > 0 else 1000]]
        return columns, rows_list

    try:
        columns, rows_list = await asyncio.wait_for(_run(), timeout=timeout_seconds)
    except asyncio.TimeoutError as exc:  # noqa: PERF203
        raise TimeoutError("Query execution timed out") from exc

    # Clean column names and rows
    normalized_cols, name_mapping = dedupe_column_names(columns)
    cleaned_rows, warn = clean_rows(rows_list)
    return normalized_cols, cleaned_rows


async def discover_schema(conn: AsyncConnection) -> Dict[str, Any]:
    """Attempt to discover schema via information_schema or sampling.

    Returns a dict: { table: { columns: [..], sample: [[..],..] } }
    """
    schema: Dict[str, Any] = {}
    try:
        # Try generic tables listing (works for SQLite via pragma)
        dialect = conn.engine.dialect.name
        if dialect == "sqlite":
            res = await conn.exec_driver_sql("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
            tables = [r[0] for r in res.fetchall()]
            for t in tables:
                colres = await conn.exec_driver_sql(f"PRAGMA table_info('{t}')")
                cols = [r[1] for r in colres.fetchall()]
                cols_norm, _ = dedupe_column_names(cols)
                sample_rows = await sample_table(conn, t, 10)
                schema[t] = {"columns": cols_norm, "sample": sample_rows}
        else:
            # Attempt information_schema
            res = await conn.exec_driver_sql(
                """
                SELECT table_schema, table_name
                FROM information_schema.tables
                WHERE table_type = 'BASE TABLE'
                """
            )
            tables = [(r[0], r[1]) for r in res.fetchall()]
            for sch, t in tables:
                colres = await conn.exec_driver_sql(
                    """
                    SELECT column_name
                    FROM information_schema.columns
                    WHERE table_schema = ? AND table_name = ?
                    ORDER BY ordinal_position
                    """,
                    (sch, t),
                )
                cols = [r[0] for r in colres.fetchall()]
                cols_norm, _ = dedupe_column_names(cols)
                sample_rows = await sample_table(conn, f"{sch}.{t}", 10)
                schema[f"{sch}.{t}"] = {"columns": cols_norm, "sample": sample_rows}
    except Exception:
        # Best-effort: ignore schema errors
        pass
    return schema


async def sample_table(conn: AsyncConnection, table: str, limit: int = 5) -> List[List[Any]]:
    try:
        result = await conn.exec_driver_sql(f"SELECT * FROM {table} LIMIT {int(limit)}")
        rows = [list(r) for r in result.fetchall()]
        cleaned, _ = clean_rows(rows)
        return cleaned
    except Exception:
        return []


def generate_sql_from_nl(question: str, schema_metadata: Dict[str, TableMetadata]) -> str:
    """Generate SQL from natural language question using schema metadata.
    
    This is a placeholder for LLM integration. In production, this would call
    an LLM service with the question and schema context.
    
    Args:
        question: Natural language question
        schema_metadata: Schema metadata from introspection
        
    Returns:
        Generated SQL query
    """
    # Simple keyword-based SQL generation for demo
    question_lower = question.lower()
    
    # Extract table names from schema
    tables = list(schema_metadata.keys())
    if not tables:
        return "SELECT 1 as no_tables"
    
    # Use first table as default
    main_table = tables[0]
    table_info = schema_metadata[main_table]
    
    # Simple keyword matching
    if any(word in question_lower for word in ['revenue', 'sales', 'amount', 'money']):
        # Look for amount/numeric columns
        numeric_cols = [col.normalized_name for col in table_info.columns if col.inferred_type == 'numeric']
        if numeric_cols:
            amount_col = numeric_cols[0]
            return f"SELECT {amount_col} FROM {main_table} LIMIT 100"
    
    if any(word in question_lower for word in ['monthly', 'month', 'date', 'time']):
        # Look for date columns
        date_cols = [col.normalized_name for col in table_info.columns if col.inferred_type == 'date']
        numeric_cols = [col.normalized_name for col in table_info.columns if col.inferred_type == 'numeric']
        
        if date_cols and numeric_cols:
            date_col = date_cols[0]
            numeric_col = numeric_cols[0]
            return f"SELECT {date_col}, {numeric_col} FROM {main_table} ORDER BY {date_col} LIMIT 100"
    
    if any(word in question_lower for word in ['category', 'group', 'type']):
        # Look for categorical columns
        cat_cols = [col.normalized_name for col in table_info.columns if col.inferred_type == 'categorical']
        if cat_cols:
            cat_col = cat_cols[0]
            return f"SELECT {cat_col}, COUNT(*) as count FROM {main_table} GROUP BY {cat_col} LIMIT 100"
    
    # Default: return all columns from first table
    all_cols = [col.normalized_name for col in table_info.columns]
    cols_str = ', '.join(all_cols) if all_cols else '*'
    return f"SELECT {cols_str} FROM {main_table} LIMIT 100"


def validate_sql(sql: str, schema_metadata: Dict[str, TableMetadata]) -> Dict[str, Any]:
    """Validate SQL query for safety and compatibility.
    
    Args:
        sql: SQL query to validate
        schema_metadata: Schema metadata for validation
        
    Returns:
        Dictionary with validation results
    """
    warnings = []
    
    try:
        # Basic safety check
        sanitized = sanitize_sql(sql)
        
        # Check for table references
        table_names = set(schema_metadata.keys())
        sql_lower = sql.lower()
        
        # Simple table name extraction (basic regex)
        import re
        table_refs = re.findall(r'\bfrom\s+(\w+)', sql_lower)
        table_refs.extend(re.findall(r'\bjoin\s+(\w+)', sql_lower))
        
        for table_ref in table_refs:
            if table_ref not in table_names:
                warnings.append(f"Unknown table: {table_ref}")
        
        # Check for column references (basic check)
        col_refs = re.findall(r'\bselect\s+([^,\s]+)', sql_lower)
        for col_ref in col_refs:
            if col_ref != '*' and not any(col_ref in [col.normalized_name for table in schema_metadata.values() for col in table.columns]):
                # This is a very basic check - in production you'd want more sophisticated parsing
                pass
        
        return {
            "is_safe": True,
            "warnings": warnings,
            "normalized_sql": sanitized,
        }
        
    except ValueError as e:
        return {
            "is_safe": False,
            "warnings": [str(e)],
            "normalized_sql": "",
        }


def suggest_charts(columns: Sequence[str], rows: Sequence[Sequence[Any]]) -> List[Dict[str, Any]]:
    kinds = detect_column_kinds(columns, rows)
    charts: List[Dict[str, Any]] = []
    # Heuristics
    date_cols = [c for c, k in kinds.items() if k == "date"]
    num_cols = [c for c, k in kinds.items() if k == "numeric"]
    cat_cols = [c for c, k in kinds.items() if k == "categorical"]

    if date_cols and num_cols:
        # Use first date as x, group by first categorical if present, show first numeric
        x = date_cols[0]
        y = num_cols[0]
        group = cat_cols[0] if cat_cols else None
        # Build series
        # Labels: sorted unique dates
        x_idx = columns.index(x)
        y_idx = columns.index(y)
        labels = sorted({r[x_idx] for r in rows if len(r) > max(x_idx, y_idx) and r[x_idx] is not None})
        if group:
            g_idx = columns.index(group)
            series_map: Dict[str, List[Optional[float]]] = {g: [] for g in sorted({r[g_idx] for r in rows if len(r) > g_idx})}
            by_label: Dict[str, Dict[str, float]] = {lbl: {} for lbl in labels}
            for r in rows:
                if len(r) <= max(x_idx, y_idx):
                    continue
                lbl = r[x_idx]
                if lbl not in by_label:
                    continue
                key = str(r[g_idx]) if len(r) > g_idx else "other"
                val = r[y_idx] if isinstance(r[y_idx], (int, float)) else None
                if val is not None:
                    by_label[lbl][key] = by_label[lbl].get(key, 0.0) + float(val)
            for name in series_map.keys():
                series_map[name] = [by_label[lbl].get(name) for lbl in labels]
            charts.append({
                "type": "line",
                "data": {"labels": labels, "series": [{"name": k, "data": v} for k, v in series_map.items()]},
            })
        else:
            values = []
            by_label: Dict[str, float] = {lbl: 0.0 for lbl in labels}
            for r in rows:
                if len(r) <= max(x_idx, y_idx):
                    continue
                lbl = r[x_idx]
                val = r[y_idx]
                if lbl in by_label and isinstance(val, (int, float)):
                    by_label[lbl] += float(val)
            values = [by_label[lbl] for lbl in labels]
            charts.append({
                "type": "line",
                "data": {"labels": labels, "series": [{"name": y, "data": values}]},
            })
        return charts

    if cat_cols and num_cols:
        c = cat_cols[0]
        n = num_cols[0]
        c_idx = columns.index(c)
        n_idx = columns.index(n)
        agg: Dict[str, float] = {}
        for r in rows:
            if len(r) <= max(c_idx, n_idx):
                continue
            key = str(r[c_idx])
            val = r[n_idx]
            if isinstance(val, (int, float)):
                agg[key] = agg.get(key, 0.0) + float(val)
        # Group small ones into Other
        items = sorted(agg.items(), key=lambda x: x[1], reverse=True)
        if len(items) > 8:
            head, tail = items[:7], items[7:]
            items = head + [("Other", sum(v for _, v in tail))]
        labels = [k for k, _ in items]
        values = [v for _, v in items]
        charts.append({"type": "bar", "data": {"labels": labels, "series": [{"name": n, "data": values}]}})
        return charts

    if num_cols and len(num_cols) == 1:
        n = num_cols[0]
        n_idx = columns.index(n)
        vals = [float(r[n_idx]) for r in rows if len(r) > n_idx and isinstance(r[n_idx], (int, float))]
        # Simple histogram with 10 bins
        if not vals:
            return charts
        min_v, max_v = min(vals), max(vals)
        if min_v == max_v:
            bins = [str(min_v)]
            counts = [len(vals)]
        else:
            step = (max_v - min_v) / 10.0
            edges = [min_v + i * step for i in range(11)]
            counts = [0] * 10
            for v in vals:
                idx = min(int((v - min_v) / step), 9)
                counts[idx] += 1
            bins = [f"{edges[i]:.2f}-{edges[i+1]:.2f}" for i in range(10)]
        charts.append({"type": "histogram", "data": {"bins": bins, "counts": counts}})
        return charts

    return charts


# Demo/test functions
if __name__ == "__main__":
    """Demo the SQL utilities with sample data."""
    from sqlalchemy import create_engine
    
    # Create in-memory SQLite for demo
    engine = create_engine("sqlite:///:memory:")
    
    with engine.connect() as conn:
        # Create sample tables
        conn.execute(text("""
            CREATE TABLE sales (
                id INTEGER PRIMARY KEY,
                order_date TEXT,
                category TEXT,
                amount REAL,
                customer_name TEXT
            )
        """))
        
        conn.execute(text("""
            INSERT INTO sales VALUES 
            (1, '2024-01-01', 'Electronics', 299.99, 'Alice Smith'),
            (2, '2024-01-02', 'Clothing', 89.50, 'Bob Jones'),
            (3, '2024-01-03', 'Electronics', 199.99, 'Carol Brown'),
            (4, '2024-01-04', 'Books', 24.99, 'David Wilson'),
            (5, '2024-01-05', 'Clothing', 149.99, 'Eve Davis')
        """))
        
        conn.commit()
    
    # Introspect schema
    schema = introspect_schema(engine)
    
    print("SQL Utilities Demo:")
    print("=" * 50)
    
    # Test SQL generation
    questions = [
        "Show me monthly sales data",
        "What are the revenue numbers?",
        "Group sales by category",
        "Show all data"
    ]
    
    for question in questions:
        print(f"\nQuestion: {question}")
        sql = generate_sql_from_nl(question, schema)
        print(f"Generated SQL: {sql}")
        
        validation = validate_sql(sql, schema)
        print(f"Validation: {validation}")
    
    # Test chart suggestions
    print(f"\nChart Suggestions:")
    print("-" * 30)
    
    # Get sample data
    with engine.connect() as conn:
        result = conn.execute(text("SELECT * FROM sales LIMIT 10"))
        rows = [list(row) for row in result.fetchall()]
        columns = list(result.keys())
    
    charts = suggest_charts(columns, rows)
    for i, chart in enumerate(charts, 1):
        print(f"{i}. {chart['type'].upper()}: {chart}")


