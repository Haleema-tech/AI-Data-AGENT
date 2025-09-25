"""LLM Integration Examples and Test Cases.

This module provides comprehensive examples and test cases for the LLM integration
module, demonstrating various usage patterns and edge cases.
"""

from __future__ import annotations

import asyncio
import json
from typing import Any, Dict, List

from .llm_integration import (
    LLMConfig,
    LLMIntegration,
    generate_sql_from_nl,
    explain_sql,
    summarize_results,
    generate_complete_response,
)
from .schema_inference import TableMetadata, ColumnMetadata


async def test_sql_generation():
    """Test SQL generation with various question types."""
    print("Testing SQL Generation")
    print("=" * 40)
    
    # Create mock schema
    schema = create_mock_schema()
    
    questions = [
        "Show me all sales data",
        "What is the total revenue by category?",
        "Which customers spent the most money?",
        "Show monthly sales trends for the last year",
        "What are the top 5 products by sales?",
        "How many orders were placed in each month?",
    ]
    
    for question in questions:
        print(f"\nQuestion: {question}")
        try:
            sql = await generate_sql_from_nl(question, schema)
            print(f"Generated SQL: {sql}")
        except Exception as e:
            print(f"Error: {e}")


async def test_sql_explanation():
    """Test SQL explanation generation."""
    print("\nTesting SQL Explanation")
    print("=" * 40)
    
    schema = create_mock_schema()
    
    sql_queries = [
        "SELECT category, SUM(amount) as revenue FROM orders GROUP BY category",
        "SELECT DATE_TRUNC('month', order_date) as month, COUNT(*) as orders FROM orders GROUP BY month",
        "SELECT customer_name, SUM(amount) as total_spent FROM orders GROUP BY customer_name ORDER BY total_spent DESC LIMIT 10",
    ]
    
    for sql in sql_queries:
        print(f"\nSQL: {sql}")
        try:
            explanation = await explain_sql(sql, schema)
            print(f"Explanation: {explanation}")
        except Exception as e:
            print(f"Error: {e}")


async def test_result_summarization():
    """Test result summarization with various data types."""
    print("\nTesting Result Summarization")
    print("=" * 40)
    
    # Test case 1: Sales data
    columns1 = ["category", "revenue", "order_count"]
    rows1 = [
        ["Electronics", 1299.99, 5],
        ["Clothing", 239.49, 3],
        ["Books", 74.97, 2],
    ]
    
    print("\nTest Case 1: Sales by Category")
    try:
        summary = await summarize_results(rows1, columns1)
        print(f"Summary: {summary}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Test case 2: Time series data
    columns2 = ["month", "sales", "growth_rate"]
    rows2 = [
        ["2024-01", 1000.0, 0.0],
        ["2024-02", 1200.0, 0.2],
        ["2024-03", 1100.0, -0.083],
        ["2024-04", 1400.0, 0.273],
    ]
    
    print("\nTest Case 2: Monthly Sales with Growth")
    try:
        summary = await summarize_results(rows2, columns2)
        print(f"Summary: {summary}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Test case 3: Customer data
    columns3 = ["customer_name", "total_orders", "avg_order_value", "last_order_date"]
    rows3 = [
        ["Alice Smith", 15, 89.99, "2024-01-15"],
        ["Bob Jones", 8, 156.75, "2024-01-10"],
        ["Carol Brown", 22, 67.50, "2024-01-20"],
    ]
    
    print("\nTest Case 3: Customer Analysis")
    try:
        summary = await summarize_results(rows3, columns3)
        print(f"Summary: {summary}")
    except Exception as e:
        print(f"Error: {e}")


async def test_complete_workflow():
    """Test complete workflow from question to response."""
    print("\nTesting Complete Workflow")
    print("=" * 40)
    
    schema = create_mock_schema()
    
    # Simulate query execution results
    columns = ["category", "revenue", "order_count"]
    rows = [
        ["Electronics", 1299.99, 5],
        ["Clothing", 239.49, 3],
        ["Books", 74.97, 2],
    ]
    
    question = "Show me revenue by category"
    
    try:
        response = await generate_complete_response(question, schema, rows, columns)
        
        print(f"Question: {question}")
        print(f"Answer: {response['answer']}")
        print(f"Generated SQL: {response['generated_sql']}")
        print(f"Explanation: {response['explanation']}")
        print(f"Warnings: {response['warnings']}")
        
    except Exception as e:
        print(f"Error: {e}")


async def test_different_llm_configs():
    """Test different LLM configurations."""
    print("\nTesting Different LLM Configs")
    print("=" * 40)
    
    schema = create_mock_schema()
    question = "Show me sales data"
    
    # Test mock mode
    print("\n1. Mock Mode (Default)")
    config_mock = LLMConfig(mock_mode=True)
    try:
        sql = await generate_sql_from_nl(question, schema, config_mock)
        print(f"SQL: {sql}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Test OpenAI config (if API key available)
    print("\n2. OpenAI Config (if API key available)")
    config_openai = LLMConfig(
        provider="openai",
        model="gpt-4o",
        mock_mode=False,  # Will fall back to mock if no API key
    )
    try:
        sql = await generate_sql_from_nl(question, schema, config_openai)
        print(f"SQL: {sql}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Test Anthropic config (if API key available)
    print("\n3. Anthropic Config (if API key available)")
    config_anthropic = LLMConfig(
        provider="anthropic",
        model="claude-3-sonnet-20240229",
        mock_mode=False,  # Will fall back to mock if no API key
    )
    try:
        sql = await generate_sql_from_nl(question, schema, config_anthropic)
        print(f"SQL: {sql}")
    except Exception as e:
        print(f"Error: {e}")


def test_error_handling():
    """Test error handling scenarios."""
    print("\nTesting Error Handling")
    print("=" * 40)
    
    schema = create_mock_schema()
    
    # Test with empty question
    print("\n1. Empty Question")
    try:
        sql = asyncio.run(generate_sql_from_nl("", schema))
        print(f"SQL: {sql}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Test with invalid schema
    print("\n2. Empty Schema")
    try:
        sql = asyncio.run(generate_sql_from_nl("Show me data", {}))
        print(f"SQL: {sql}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Test with empty results
    print("\n3. Empty Results")
    try:
        summary = asyncio.run(summarize_results([], []))
        print(f"Summary: {summary}")
    except Exception as e:
        print(f"Error: {e}")


def test_frontend_integration():
    """Test integration with frontend JSON structure."""
    print("\nTesting Frontend Integration")
    print("=" * 40)
    
    # Simulate frontend request
    frontend_request = {
        "question": "Show me revenue by category",
        "chart_preference": "bar",
        "max_rows": 100
    }
    
    # Simulate database response
    columns = ["category", "revenue", "order_count"]
    rows = [
        ["Electronics", 1299.99, 5],
        ["Clothing", 239.49, 3],
        ["Books", 74.97, 2],
    ]
    
    # Create response in frontend format
    response = {
        "answer": "Mock summary of revenue by category",
        "tables": [{
            "name": "revenue_by_category",
            "columns": columns,
            "rows": rows
        }],
        "charts": [{
            "type": "bar",
            "data": {
                "labels": ["Electronics", "Clothing", "Books"],
                "series": [{"name": "revenue", "data": [1299.99, 239.49, 74.97]}]
            }
        }],
        "generated_sql": "SELECT category, SUM(amount) as revenue FROM orders GROUP BY category",
        "explanation": "Mock explanation of the SQL query",
        "warnings": []
    }
    
    print("Frontend Request:")
    print(json.dumps(frontend_request, indent=2))
    
    print("\nFrontend Response:")
    print(json.dumps(response, indent=2))


def create_mock_schema() -> Dict[str, TableMetadata]:
    """Create mock schema for testing."""
    columns = [
        ColumnMetadata("id", "id", "numeric", [1, 2, 3, 4, 5]),
        ColumnMetadata("order_date", "order_date", "date", ["2024-01-01", "2024-01-02", "2024-01-03"]),
        ColumnMetadata("category", "category", "categorical", ["Electronics", "Clothing", "Books"]),
        ColumnMetadata("amount", "amount", "numeric", [299.99, 89.50, 199.99, 24.99, 149.99]),
        ColumnMetadata("customer_name", "customer_name", "text", ["Alice Smith", "Bob Jones", "Carol Brown"]),
    ]
    
    table = TableMetadata(
        table_name="orders",
        columns=columns,
        row_count=5,
        sample_rows=[
            [1, "2024-01-01", "Electronics", 299.99, "Alice Smith"],
            [2, "2024-01-02", "Clothing", 89.50, "Bob Jones"],
            [3, "2024-01-03", "Electronics", 199.99, "Carol Brown"],
            [4, "2024-01-04", "Books", 24.99, "David Wilson"],
            [5, "2024-01-05", "Clothing", 149.99, "Eve Davis"],
        ]
    )
    
    return {"orders": table}


async def run_all_tests():
    """Run all test cases."""
    print("LLM Integration Test Suite")
    print("=" * 60)
    
    await test_sql_generation()
    await test_sql_explanation()
    await test_result_summarization()
    await test_complete_workflow()
    await test_different_llm_configs()
    test_error_handling()
    test_frontend_integration()
    
    print("\n" + "=" * 60)
    print("All tests completed!")


if __name__ == "__main__":
    """Run the test suite."""
    asyncio.run(run_all_tests())
