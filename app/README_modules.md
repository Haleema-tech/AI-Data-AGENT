# AI Data Agent - Python Modules

This directory contains production-ready Python modules for database introspection, schema inference, query generation, and safe execution for the AI Data Agent backend.

## Module Overview

### `schema_inference.py`
**Purpose**: Robust database schema introspection and column normalization

**Key Features**:
- Handles messy real-world schemas (unnamed columns, duplicates, inconsistent casing)
- Infers column types: numeric, categorical, date/time, text
- Normalizes column names to safe identifiers (col_1, col_2, etc.)
- Works with SQLite and PostgreSQL
- Returns structured metadata with original vs normalized names

**Main Functions**:
- `introspect_schema(engine)` - Sync schema introspection
- `introspect_schema_async(conn)` - Async schema introspection
- `normalize_column_name(name, index)` - Clean column names
- `dedupe_column_names(names)` - Handle duplicate names
- `infer_column_type(values)` - Detect data types

### `sql_utils.py`
**Purpose**: Safe SQL execution, validation, and natural language to SQL generation

**Key Features**:
- SQL injection prevention with parameterized queries
- Blocks dangerous operations (DROP, DELETE, INSERT, UPDATE, etc.)
- Row limits and query timeouts
- Natural language to SQL generation (placeholder for LLM integration)
- SQL validation with schema compatibility checks

**Main Functions**:
- `execute_safe_sql(conn, sql, params, max_rows, timeout)` - Safe query execution
- `sanitize_sql(sql)` - Remove dangerous SQL operations
- `generate_sql_from_nl(question, schema)` - Convert natural language to SQL
- `validate_sql(sql, schema)` - Validate SQL safety and compatibility
- `suggest_charts(columns, rows)` - Basic chart suggestions

### `chart_suggestions.py`
**Purpose**: Advanced chart type recommendations based on data analysis

**Key Features**:
- Analyzes column types and data distributions
- Suggests appropriate chart types (line, bar, pie, histogram, scatter)
- Handles time series, categorical, and numeric data
- Returns structured chart configurations with confidence scores
- Works with both raw data and TableMetadata objects

**Main Functions**:
- `suggest_charts(table)` - Advanced chart suggestions from TableMetadata
- `suggest_charts_from_data(columns, rows, types)` - Chart suggestions from raw data
- `analyze_column_distribution(values)` - Analyze data distribution
- `suggest_time_series_charts(table)` - Time series specific suggestions
- `suggest_categorical_charts(table)` - Categorical data suggestions

### `data_cleaning.py`
**Purpose**: Data cleaning and type coercion utilities

**Key Features**:
- Normalizes column names and handles duplicates
- Coerces string values to appropriate types (numeric, date)
- Handles missing values and empty strings
- Trims whitespace and cleans data
- Detects column types from sample data

**Main Functions**:
- `normalize_column_name(name, index)` - Clean column names
- `dedupe_column_names(names)` - Handle duplicate names
- `coerce_numeric(value)` - Convert strings to numbers
- `try_parse_date(value)` - Parse date strings
- `clean_cell(value)` - Clean individual cell values
- `detect_column_kinds(columns, rows)` - Infer column types

## Usage Examples

### Basic Workflow

```python
from sqlalchemy import create_engine
from app.schema_inference import introspect_schema
from app.sql_utils import generate_sql_from_nl, execute_safe_sql, validate_sql
from app.chart_suggestions import suggest_charts_from_data

# 1. Connect to database
engine = create_engine("sqlite:///data.db")

# 2. Introspect schema
schema = introspect_schema(engine)

# 3. Generate SQL from natural language
question = "Show me monthly sales data"
sql = generate_sql_from_nl(question, schema)

# 4. Validate SQL
validation = validate_sql(sql, schema)
if validation['is_safe']:
    # 5. Execute SQL safely
    with engine.connect() as conn:
        columns, rows = execute_safe_sql(conn, sql, max_rows=1000)
    
    # 6. Suggest charts
    charts = suggest_charts_from_data(columns, rows)
    print(f"Suggested charts: {charts}")
```

### Async Workflow

```python
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from app.schema_inference import introspect_schema_async
from app.sql_utils import execute_safe_sql

async def async_example():
    engine = create_async_engine("sqlite+aiosqlite:///data.db")
    
    async with engine.begin() as conn:
        # Introspect schema
        schema = await introspect_schema_async(conn)
        
        # Generate and execute SQL
        sql = generate_sql_from_nl("Show sales by category", schema)
        columns, rows = await execute_safe_sql(conn, sql)
        
        # Suggest charts
        charts = suggest_charts_from_data(columns, rows)
        return charts

# Run async example
charts = asyncio.run(async_example())
```

### FastAPI Integration

```python
from fastapi import Depends, HTTPException
from app.db import get_connection
from app.schema_inference import introspect_schema_async
from app.sql_utils import generate_sql_from_nl, execute_safe_sql, validate_sql

@app.post("/api/query")
async def query_endpoint(question: str, conn = Depends(get_connection)):
    try:
        # Get schema
        schema = await introspect_schema_async(conn)
        
        # Generate SQL
        sql = generate_sql_from_nl(question, schema)
        
        # Validate SQL
        validation = validate_sql(sql, schema)
        if not validation['is_safe']:
            raise HTTPException(status_code=400, detail="Unsafe SQL")
        
        # Execute SQL
        columns, rows = await execute_safe_sql(conn, sql)
        
        # Return results
        return {
            "question": question,
            "sql": validation['normalized_sql'],
            "data": {"columns": columns, "rows": rows},
            "warnings": validation['warnings']
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

## Testing

Each module includes demo functions that can be run directly:

```bash
# Test schema inference
python -m app.schema_inference

# Test SQL utilities
python -m app.sql_utils

# Test chart suggestions
python -m app.chart_suggestions

# Run comprehensive example
python -m app.example_usage
```

## Production Considerations

1. **Database Connection Pooling**: Use connection pooling for production
2. **SQL Injection Prevention**: Always use parameterized queries
3. **Performance Optimization**: Implement query caching and limits
4. **Error Handling**: Comprehensive error handling and logging
5. **Security**: Restrict database permissions, validate all inputs
6. **Monitoring**: Log queries, monitor performance, implement health checks
7. **LLM Integration**: Replace mock functions with real LLM calls

## Dependencies

- `sqlalchemy>=2.0.0` - Database ORM
- `aiosqlite>=0.20.0` - Async SQLite support
- `typing-extensions>=4.6.0` - Type hints support

## File Structure

```
app/
├── schema_inference.py    # Schema introspection and normalization
├── sql_utils.py          # Safe SQL execution and validation
├── chart_suggestions.py  # Chart type recommendations
├── data_cleaning.py      # Data cleaning utilities
├── example_usage.py      # Usage examples and integration guide
└── README_modules.md     # This documentation
```

## Integration with FastAPI Backend

These modules are designed to integrate seamlessly with the FastAPI backend in `main.py`. The backend uses these modules to:

1. Introspect database schemas on startup
2. Generate SQL from natural language questions
3. Validate and execute SQL safely
4. Clean and normalize data
5. Suggest appropriate chart types
6. Return structured responses to the frontend

The modules handle all the complex database operations while providing a clean, type-safe interface for the FastAPI endpoints.
