"""Schema discovery and introspection utilities for AI Data Agent.

This module provides robust database schema introspection that handles messy
real-world schemas with unnamed columns, duplicates, inconsistent casing, etc.
"""

from __future__ import annotations

import re
from datetime import datetime
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

from sqlalchemy import text
from sqlalchemy.engine import Engine
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncEngine

from .data_cleaning import clean_cell, coerce_numeric, try_parse_date


class ColumnMetadata:
    """Metadata for a database column."""
    
    def __init__(
        self,
        original_name: str,
        normalized_name: str,
        inferred_type: str,
        sample_values: List[Any],
        null_count: int = 0,
        unique_count: int = 0,
    ):
        self.original_name = original_name
        self.normalized_name = normalized_name
        self.inferred_type = inferred_type  # 'numeric', 'date', 'categorical', 'text'
        self.sample_values = sample_values
        self.null_count = null_count
        self.unique_count = unique_count


class TableMetadata:
    """Metadata for a database table."""
    
    def __init__(
        self,
        table_name: str,
        columns: List[ColumnMetadata],
        row_count: int = 0,
        sample_rows: List[List[Any]] = None,
    ):
        self.table_name = table_name
        self.columns = columns
        self.row_count = row_count
        self.sample_rows = sample_rows or []


def normalize_column_name(name: Optional[str], index: int) -> str:
    """Normalize a column name to a clean, safe identifier.
    
    Args:
        name: Original column name (may be None or empty)
        index: Column index for fallback naming
        
    Returns:
        Normalized column name (e.g., 'col_1', 'user_name', 'order_date')
    """
    if not name or not name.strip():
        return f"col_{index + 1}"
    
    # Clean and normalize
    cleaned = re.sub(r'\s+', '_', name.strip().lower())
    cleaned = re.sub(r'[^0-9a-zA-Z_]', '_', cleaned)
    cleaned = re.sub(r'_+', '_', cleaned).strip('_')
    
    # Ensure it starts with letter or underscore
    if cleaned and cleaned[0].isdigit():
        cleaned = f"col_{cleaned}"
    
    return cleaned or f"col_{index + 1}"


def dedupe_column_names(names: Sequence[str]) -> Tuple[List[str], Dict[str, str]]:
    """Deduplicate column names by adding numeric suffixes.
    
    Args:
        names: List of column names (may have duplicates)
        
    Returns:
        Tuple of (normalized_names, original_to_normalized_mapping)
    """
    seen: Dict[str, int] = {}
    result: List[str] = []
    mapping: Dict[str, str] = {}
    
    for idx, name in enumerate(names):
        base = normalize_column_name(name, idx)
        count = seen.get(base, 0)
        seen[base] = count + 1
        
        if count == 0:
            normalized = base
        else:
            normalized = f"{base}_{count + 1}"
        
        result.append(normalized)
        mapping[normalized] = name or f"col_{idx + 1}"
    
    return result, mapping


def infer_column_type(values: List[Any]) -> str:
    """Infer the most likely data type for a column based on sample values.
    
    Args:
        values: Sample values from the column
        
    Returns:
        Inferred type: 'numeric', 'date', 'categorical', or 'text'
    """
    if not values:
        return 'text'
    
    # Count different types
    numeric_count = 0
    date_count = 0
    non_null_count = 0
    
    for value in values:
        if value is None:
            continue
        non_null_count += 1
        
        # Check if numeric
        if isinstance(value, (int, float)):
            numeric_count += 1
        elif isinstance(value, str):
            if coerce_numeric(value) is not None:
                numeric_count += 1
            elif try_parse_date(value) is not None:
                date_count += 1
    
    if non_null_count == 0:
        return 'text'
    
    # Determine type based on majority
    numeric_ratio = numeric_count / non_null_count
    date_ratio = date_count / non_null_count
    
    if date_ratio > 0.5:
        return 'date'
    elif numeric_ratio > 0.5:
        return 'numeric'
    elif non_null_count <= 20:  # Likely categorical if few unique values
        return 'categorical'
    else:
        return 'text'


async def introspect_schema_async(conn: AsyncConnection) -> Dict[str, TableMetadata]:
    """Introspect database schema asynchronously.
    
    Args:
        conn: Async database connection
        
    Returns:
        Dictionary mapping table names to TableMetadata objects
    """
    schema: Dict[str, TableMetadata] = {}
    dialect = conn.engine.dialect.name
    
    try:
        if dialect == "sqlite":
            # Get table list
            result = await conn.execute(text(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
            ))
            tables = [row[0] for row in result.fetchall()]
            
            for table_name in tables:
                # Get column info
                col_result = await conn.execute(text(f"PRAGMA table_info('{table_name}')"))
                col_info = col_result.fetchall()
                
                # Get row count
                count_result = await conn.execute(text(f"SELECT COUNT(*) FROM {table_name}"))
                row_count = count_result.scalar() or 0
                
                # Sample data
                sample_result = await conn.execute(text(f"SELECT * FROM {table_name} LIMIT 50"))
                sample_rows = [list(row) for row in sample_result.fetchall()]
                
                # Process columns
                original_names = [col[1] for col in col_info]
                normalized_names, name_mapping = dedupe_column_names(original_names)
                
                columns = []
                for i, (orig, norm) in enumerate(zip(original_names, normalized_names)):
                    # Get sample values for this column
                    col_values = [row[i] for row in sample_rows if i < len(row)]
                    
                    # Infer type
                    inferred_type = infer_column_type(col_values)
                    
                    # Count nulls and uniques
                    null_count = sum(1 for v in col_values if v is None)
                    unique_count = len(set(v for v in col_values if v is not None))
                    
                    column = ColumnMetadata(
                        original_name=orig,
                        normalized_name=norm,
                        inferred_type=inferred_type,
                        sample_values=col_values[:10],  # Keep first 10 samples
                        null_count=null_count,
                        unique_count=unique_count,
                    )
                    columns.append(column)
                
                table = TableMetadata(
                    table_name=table_name,
                    columns=columns,
                    row_count=row_count,
                    sample_rows=sample_rows,
                )
                schema[table_name] = table
                
        else:
            # PostgreSQL/other databases using information_schema
            result = await conn.execute(text("""
                SELECT table_schema, table_name
                FROM information_schema.tables
                WHERE table_type = 'BASE TABLE'
                ORDER BY table_schema, table_name
            """))
            tables = [(row[0], row[1]) for row in result.fetchall()]
            
            for schema_name, table_name in tables:
                full_name = f"{schema_name}.{table_name}"
                
                # Get column info
                col_result = await conn.execute(text("""
                    SELECT column_name, data_type, is_nullable
                    FROM information_schema.columns
                    WHERE table_schema = :schema AND table_name = :table
                    ORDER BY ordinal_position
                """), {"schema": schema_name, "table": table_name})
                
                col_info = col_result.fetchall()
                
                # Get row count
                count_result = await conn.execute(text(f"SELECT COUNT(*) FROM {full_name}"))
                row_count = count_result.scalar() or 0
                
                # Sample data
                sample_result = await conn.execute(text(f"SELECT * FROM {full_name} LIMIT 50"))
                sample_rows = [list(row) for row in sample_result.fetchall()]
                
                # Process columns
                original_names = [col[0] for col in col_info]
                normalized_names, name_mapping = dedupe_column_names(original_names)
                
                columns = []
                for i, (orig, norm) in enumerate(zip(original_names, normalized_names)):
                    col_values = [row[i] for row in sample_rows if i < len(row)]
                    inferred_type = infer_column_type(col_values)
                    
                    null_count = sum(1 for v in col_values if v is None)
                    unique_count = len(set(v for v in col_values if v is not None))
                    
                    column = ColumnMetadata(
                        original_name=orig,
                        normalized_name=norm,
                        inferred_type=inferred_type,
                        sample_values=col_values[:10],
                        null_count=null_count,
                        unique_count=unique_count,
                    )
                    columns.append(column)
                
                table = TableMetadata(
                    table_name=full_name,
                    columns=columns,
                    row_count=row_count,
                    sample_rows=sample_rows,
                )
                schema[full_name] = table
                
    except Exception as e:
        # Log error but don't fail completely
        import logging
        logging.getLogger(__name__).warning(f"Schema introspection error: {e}")
    
    return schema


def introspect_schema(engine: Union[Engine, AsyncEngine]) -> Dict[str, TableMetadata]:
    """Synchronous wrapper for schema introspection.
    
    Args:
        engine: SQLAlchemy engine (sync or async)
        
    Returns:
        Dictionary mapping table names to TableMetadata objects
    """
    if hasattr(engine, 'dialect') and hasattr(engine.dialect, 'name'):
        # Sync engine
        schema: Dict[str, TableMetadata] = {}
        dialect = engine.dialect.name
        
        try:
            with engine.connect() as conn:
                if dialect == "sqlite":
                    result = conn.execute(text(
                        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
                    ))
                    tables = [row[0] for row in result.fetchall()]
                    
                    for table_name in tables:
                        col_result = conn.execute(text(f"PRAGMA table_info('{table_name}')"))
                        col_info = col_result.fetchall()
                        
                        count_result = conn.execute(text(f"SELECT COUNT(*) FROM {table_name}"))
                        row_count = count_result.scalar() or 0
                        
                        sample_result = conn.execute(text(f"SELECT * FROM {table_name} LIMIT 50"))
                        sample_rows = [list(row) for row in sample_result.fetchall()]
                        
                        original_names = [col[1] for col in col_info]
                        normalized_names, name_mapping = dedupe_column_names(original_names)
                        
                        columns = []
                        for i, (orig, norm) in enumerate(zip(original_names, normalized_names)):
                            col_values = [row[i] for row in sample_rows if i < len(row)]
                            inferred_type = infer_column_type(col_values)
                            
                            null_count = sum(1 for v in col_values if v is None)
                            unique_count = len(set(v for v in col_values if v is not None))
                            
                            column = ColumnMetadata(
                                original_name=orig,
                                normalized_name=norm,
                                inferred_type=inferred_type,
                                sample_values=col_values[:10],
                                null_count=null_count,
                                unique_count=unique_count,
                            )
                            columns.append(column)
                        
                        table = TableMetadata(
                            table_name=table_name,
                            columns=columns,
                            row_count=row_count,
                            sample_rows=sample_rows,
                        )
                        schema[table_name] = table
                        
        except Exception as e:
            import logging
            logging.getLogger(__name__).warning(f"Schema introspection error: {e}")
        
        return schema
    else:
        # Async engine - would need to be run in async context
        raise ValueError("Async engine requires async context. Use introspect_schema_async() instead.")


def get_schema_summary(schema: Dict[str, TableMetadata]) -> Dict[str, Any]:
    """Get a summary of the schema for LLM consumption.
    
    Args:
        schema: Schema metadata dictionary
        
    Returns:
        Simplified schema summary
    """
    summary = {}
    
    for table_name, table in schema.items():
        summary[table_name] = {
            "row_count": table.row_count,
            "columns": [
                {
                    "name": col.normalized_name,
                    "original_name": col.original_name,
                    "type": col.inferred_type,
                    "null_count": col.null_count,
                    "unique_count": col.unique_count,
                }
                for col in table.columns
            ]
        }
    
    return summary


# Demo/test functions
if __name__ == "__main__":
    """Demo the schema inference with sample data."""
    from sqlalchemy import create_engine
    
    # Create in-memory SQLite for demo
    engine = create_engine("sqlite:///:memory:")
    
    with engine.connect() as conn:
        # Create sample tables with messy schema
        conn.execute(text("""
            CREATE TABLE messy_orders (
                id INTEGER PRIMARY KEY,
                'Order Date' TEXT,
                'Customer Name ' TEXT,
                'Amount' REAL,
                '' TEXT,  -- unnamed column
                'amount' REAL,  -- duplicate name
                'Order Date' TEXT  -- duplicate name
            )
        """))
        
        conn.execute(text("""
            INSERT INTO messy_orders VALUES 
            (1, '2024-01-01', 'Alice Smith', 100.50, 'note1', 100.50, '2024-01-01'),
            (2, '2024-01-02', 'Bob Jones', 250.75, 'note2', 250.75, '2024-01-02'),
            (3, '2024-01-03', 'Carol Brown', 175.25, 'note3', 175.25, '2024-01-03')
        """))
        
        conn.commit()
    
    # Introspect schema
    schema = introspect_schema(engine)
    
    print("Schema Introspection Demo:")
    print("=" * 50)
    
    for table_name, table in schema.items():
        print(f"\nTable: {table_name}")
        print(f"Rows: {table.row_count}")
        print("Columns:")
        
        for col in table.columns:
            print(f"  {col.normalized_name} ({col.inferred_type})")
            print(f"    Original: '{col.original_name}'")
            print(f"    Nulls: {col.null_count}, Unique: {col.unique_count}")
            print(f"    Sample: {col.sample_values[:3]}")
    
    print(f"\nSchema Summary for LLM:")
    print(get_schema_summary(schema))
