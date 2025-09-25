"""Example usage and integration guide for AI Data Agent modules.

This module demonstrates how to use the schema inference, SQL utilities,
and chart suggestions together in a production-ready workflow.
"""

from __future__ import annotations

import asyncio
from typing import Any, Dict, List

from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import create_async_engine

from .schema_inference import introspect_schema, introspect_schema_async
from .sql_utils import execute_safe_sql, generate_sql_from_nl, validate_sql, suggest_charts
from .chart_suggestions import suggest_charts as suggest_charts_advanced


async def async_workflow_example():
    """Example of async workflow with database introspection and query execution."""
    # Create async engine
    engine = create_async_engine("sqlite+aiosqlite:///./data/demo.db")
    
    async with engine.begin() as conn:
        # 1. Introspect schema
        print("1. Introspecting database schema...")
        schema = await introspect_schema_async(conn)
        
        for table_name, table in schema.items():
            print(f"   Table: {table_name} ({table.row_count} rows)")
            for col in table.columns:
                print(f"     - {col.normalized_name} ({col.inferred_type})")
        
        # 2. Generate SQL from natural language
        print("\n2. Generating SQL from natural language...")
        question = "Show me monthly sales data grouped by category"
        sql = generate_sql_from_nl(question, schema)
        print(f"   Question: {question}")
        print(f"   Generated SQL: {sql}")
        
        # 3. Validate SQL
        print("\n3. Validating SQL...")
        validation = validate_sql(sql, schema)
        print(f"   Safe: {validation['is_safe']}")
        if validation['warnings']:
            print(f"   Warnings: {validation['warnings']}")
        
        # 4. Execute SQL safely
        if validation['is_safe']:
            print("\n4. Executing SQL...")
            try:
                columns, rows = await execute_safe_sql(conn, sql, max_rows=100)
                print(f"   Retrieved {len(rows)} rows with columns: {columns}")
                
                # 5. Suggest charts
                print("\n5. Suggesting charts...")
                charts = suggest_charts(columns, rows)
                for i, chart in enumerate(charts, 1):
                    print(f"   Chart {i}: {chart['type']} - {chart}")
                    
            except Exception as e:
                print(f"   Error executing SQL: {e}")
    
    await engine.dispose()


def sync_workflow_example():
    """Example of synchronous workflow."""
    # Create sync engine
    engine = create_engine("sqlite:///./data/demo.db")
    
    with engine.connect() as conn:
        # 1. Introspect schema
        print("1. Introspecting database schema...")
        schema = introspect_schema(engine)
        
        for table_name, table in schema.items():
            print(f"   Table: {table_name} ({table.row_count} rows)")
            for col in table.columns:
                print(f"     - {col.normalized_name} ({col.inferred_type})")
        
        # 2. Generate and validate SQL
        print("\n2. Generating and validating SQL...")
        questions = [
            "Show me all sales data",
            "What are the revenue numbers by category?",
            "Group sales by month and category",
        ]
        
        for question in questions:
            print(f"\n   Question: {question}")
            sql = generate_sql_from_nl(question, schema)
            print(f"   SQL: {sql}")
            
            validation = validate_sql(sql, schema)
            print(f"   Safe: {validation['is_safe']}")
            
            if validation['warnings']:
                print(f"   Warnings: {validation['warnings']}")


def integration_with_fastapi_example():
    """Example of how to integrate with FastAPI endpoints."""
    from fastapi import Depends, HTTPException
    from .db import get_connection
    
    async def query_endpoint(
        question: str,
        max_rows: int = 1000,
        conn = Depends(get_connection)
    ):
        """Example FastAPI endpoint using the modules."""
        try:
            # 1. Get schema
            schema = await introspect_schema_async(conn)
            
            # 2. Generate SQL
            sql = generate_sql_from_nl(question, schema)
            
            # 3. Validate SQL
            validation = validate_sql(sql, schema)
            if not validation['is_safe']:
                raise HTTPException(status_code=400, detail=f"Unsafe SQL: {validation['warnings']}")
            
            # 4. Execute SQL
            columns, rows = await execute_safe_sql(conn, sql, max_rows=max_rows)
            
            # 5. Suggest charts
            charts = suggest_charts(columns, rows)
            
            # 6. Return structured response
            return {
                "question": question,
                "sql": validation['normalized_sql'],
                "data": {
                    "columns": columns,
                    "rows": rows,
                    "row_count": len(rows),
                },
                "charts": charts,
                "warnings": validation['warnings'],
            }
            
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))


def advanced_chart_suggestions_example():
    """Example using advanced chart suggestions with TableMetadata."""
    from .schema_inference import TableMetadata, ColumnMetadata
    
    # Create sample table metadata
    columns = [
        ColumnMetadata("date", "date", "date", ["2024-01-01", "2024-01-02", "2024-01-03"]),
        ColumnMetadata("category", "category", "categorical", ["Electronics", "Clothing", "Books"]),
        ColumnMetadata("sales", "sales", "numeric", [1000.0, 1500.0, 800.0]),
        ColumnMetadata("profit", "profit", "numeric", [200.0, 300.0, 160.0]),
    ]
    
    table = TableMetadata(
        table_name="sales_data",
        columns=columns,
        sample_rows=[
            ["2024-01-01", "Electronics", 1000.0, 200.0],
            ["2024-01-02", "Clothing", 1500.0, 300.0],
            ["2024-01-03", "Books", 800.0, 160.0],
        ],
    )
    
    print("Advanced Chart Suggestions:")
    print("=" * 50)
    
    suggestions = suggest_charts_advanced(table)
    
    for i, suggestion in enumerate(suggestions, 1):
        print(f"\n{i}. {suggestion.chart_type.upper()} Chart")
        print(f"   X-axis: {suggestion.x_column}")
        print(f"   Y-axis: {suggestion.y_columns}")
        print(f"   Group by: {suggestion.group_by}")
        print(f"   Notes: {suggestion.notes}")
        print(f"   Confidence: {suggestion.confidence:.1%}")
        print(f"   JSON: {suggestion.to_dict()}")


def production_considerations():
    """Production considerations and best practices."""
    print("Production Considerations:")
    print("=" * 50)
    
    considerations = [
        "1. Database Connection Pooling:",
        "   - Use connection pooling for production",
        "   - Set appropriate pool size and timeout",
        "   - Monitor connection usage",
        "",
        "2. SQL Injection Prevention:",
        "   - Always use parameterized queries",
        "   - Validate and sanitize all user input",
        "   - Use the provided sanitize_sql() function",
        "",
        "3. Performance Optimization:",
        "   - Implement query caching for common questions",
        "   - Use database indexes effectively",
        "   - Limit result sets with max_rows",
        "   - Consider query timeouts",
        "",
        "4. Error Handling:",
        "   - Implement comprehensive error handling",
        "   - Log errors for debugging",
        "   - Return user-friendly error messages",
        "   - Handle database connection failures gracefully",
        "",
        "5. Security:",
        "   - Restrict database user permissions",
        "   - Use read-only database users when possible",
        "   - Implement authentication and authorization",
        "   - Validate all SQL queries before execution",
        "",
        "6. Monitoring and Logging:",
        "   - Log all SQL queries and execution times",
        "   - Monitor database performance",
        "   - Track error rates and response times",
        "   - Implement health checks",
        "",
        "7. LLM Integration:",
        "   - Replace mock SQL generation with real LLM calls",
        "   - Implement proper prompt engineering",
        "   - Add retry logic for LLM failures",
        "   - Cache LLM responses when appropriate",
    ]
    
    for consideration in considerations:
        print(consideration)


if __name__ == "__main__":
    """Run all examples."""
    print("AI Data Agent - Example Usage")
    print("=" * 60)
    
    # Run sync example
    print("\n" + "="*60)
    print("SYNCHRONOUS WORKFLOW EXAMPLE")
    print("="*60)
    sync_workflow_example()
    
    # Run advanced chart suggestions
    print("\n" + "="*60)
    print("ADVANCED CHART SUGGESTIONS EXAMPLE")
    print("="*60)
    advanced_chart_suggestions_example()
    
    # Show production considerations
    print("\n" + "="*60)
    print("PRODUCTION CONSIDERATIONS")
    print("="*60)
    production_considerations()
    
    # Run async example (if in async context)
    print("\n" + "="*60)
    print("ASYNC WORKFLOW EXAMPLE")
    print("="*60)
    print("To run async example, use: asyncio.run(async_workflow_example())")
    
    print("\n" + "="*60)
    print("INTEGRATION COMPLETE")
    print("="*60)
    print("The modules are ready for production use!")
    print("See integration_with_fastapi_example() for FastAPI integration.")
