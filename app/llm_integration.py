"""LLM Integration Module for AI Data Agent.

This module provides LLM-powered SQL generation, explanation, and result
summarization for the AI Data Agent backend. It includes both real LLM
integration and mock modes for development and testing.

Key Features:
- Natural language to SQL generation with schema awareness
- SQL explanation and assumption detection
- Query result summarization with insights
- Mock mode for testing without API keys
- Async support for production use
- Safety validation and error handling
"""

from __future__ import annotations

import asyncio
import json
import os
import re
from typing import Any, Dict, List, Optional, Union

from .schema_inference import TableMetadata
from .sql_utils import validate_sql


class LLMConfig:
    """Configuration for LLM integration."""
    
    def __init__(
        self,
        provider: str = "openai",
        model: str = "gpt-4o",
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        max_tokens: int = 2000,
        temperature: float = 0.1,
        mock_mode: bool = True,
    ):
        self.provider = provider
        self.model = model
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.base_url = base_url or os.getenv("LLM_BASE_URL")
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.mock_mode = mock_mode or os.getenv("LLM_MOCK", "1") == "1"


class LLMResponse:
    """Structured response from LLM operations."""
    
    def __init__(
        self,
        content: str,
        success: bool = True,
        error: Optional[str] = None,
        warnings: List[str] = None,
        usage: Optional[Dict[str, Any]] = None,
    ):
        self.content = content
        self.success = success
        self.error = error
        self.warnings = warnings or []
        self.usage = usage or {}


class LLMIntegration:
    """Main LLM integration class."""
    
    def __init__(self, config: Optional[LLMConfig] = None):
        self.config = config or LLMConfig()
        self._client = None
    
    async def _get_client(self):
        """Get or create LLM client."""
        if self._client is not None:
            return self._client
        
        if self.config.mock_mode:
            return None
        
        if self.config.provider == "openai":
            try:
                import openai
                self._client = openai.AsyncOpenAI(
                    api_key=self.config.api_key,
                    base_url=self.config.base_url,
                )
                return self._client
            except ImportError:
                raise ImportError("OpenAI package not installed. Run: pip install openai")
        
        elif self.config.provider == "anthropic":
            try:
                import anthropic
                self._client = anthropic.AsyncAnthropic(
                    api_key=self.config.api_key,
                )
                return self._client
            except ImportError:
                raise ImportError("Anthropic package not installed. Run: pip install anthropic")
        
        else:
            raise ValueError(f"Unsupported LLM provider: {self.config.provider}")
    
    def _create_schema_context(self, schema_metadata: Dict[str, TableMetadata]) -> str:
        """Create schema context for LLM prompts."""
        context_parts = ["Database Schema:"]
        
        for table_name, table in schema_metadata.items():
            context_parts.append(f"\nTable: {table_name} ({table.row_count} rows)")
            context_parts.append("Columns:")
            
            for col in table.columns:
                context_parts.append(
                    f"  - {col.normalized_name} ({col.inferred_type})"
                    f" - Original: '{col.original_name}'"
                    f" - Nulls: {col.null_count}, Unique: {col.unique_count}"
                )
                
                # Add sample values for context
                if col.sample_values:
                    samples = col.sample_values[:3]
                    context_parts.append(f"    Sample values: {samples}")
        
        return "\n".join(context_parts)
    
    def _create_sql_prompt(self, question: str, schema_context: str) -> str:
        """Create prompt for SQL generation."""
        return f"""You are a SQL expert. Generate a safe SQL query based on the user's question.

RULES:
1. ONLY generate SELECT statements or CTEs (WITH clauses)
2. NO DDL/DML operations (CREATE, DROP, INSERT, UPDATE, DELETE, etc.)
3. Use the exact column names from the schema
4. Include appropriate WHERE clauses and LIMIT statements
5. Use proper JOINs when needed
6. Return ONLY the SQL query, no explanations or markdown

Database Schema:
{schema_context}

User Question: {question}

SQL Query:"""
    
    def _create_explanation_prompt(self, sql: str, schema_context: str) -> str:
        """Create prompt for SQL explanation."""
        return f"""Explain this SQL query in natural language. Include:
1. What the query does
2. Any assumptions made
3. Potential data issues or limitations
4. Key columns and tables used

Database Schema:
{schema_context}

SQL Query:
{sql}

Explanation:"""
    
    def _create_summary_prompt(self, columns: List[str], rows: List[List[Any]]) -> str:
        """Create prompt for result summarization."""
        # Create sample data for context
        sample_data = []
        for i, row in enumerate(rows[:5]):  # First 5 rows
            row_dict = {col: val for col, val in zip(columns, row)}
            sample_data.append(row_dict)
        
        data_context = json.dumps(sample_data, indent=2, default=str)
        
        return f"""Summarize these query results in a concise, human-readable way. Include:
1. Key findings and insights
2. Trends or patterns if visible
3. Totals, averages, or other aggregates
4. Notable data points
5. Any data quality issues

Columns: {columns}
Total rows: {len(rows)}

Sample data:
{data_context}

Summary:"""
    
    async def _call_llm(self, prompt: str, system_prompt: str = "") -> LLMResponse:
        """Call the LLM with the given prompt."""
        if self.config.mock_mode:
            return self._mock_llm_call(prompt, system_prompt)
        
        try:
            client = await self._get_client()
            
            if self.config.provider == "openai":
                response = await client.chat.completions.create(
                    model=self.config.model,
                    messages=[
                        {"role": "system", "content": system_prompt} if system_prompt else None,
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=self.config.max_tokens,
                    temperature=self.config.temperature,
                )
                
                content = response.choices[0].message.content
                usage = {
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completion_tokens": response.usage.completion_tokens,
                    "total_tokens": response.usage.total_tokens,
                }
                
                return LLMResponse(content=content, usage=usage)
            
            elif self.config.provider == "anthropic":
                response = await client.messages.create(
                    model=self.config.model,
                    max_tokens=self.config.max_tokens,
                    temperature=self.config.temperature,
                    system=system_prompt,
                    messages=[{"role": "user", "content": prompt}]
                )
                
                content = response.content[0].text
                usage = {
                    "input_tokens": response.usage.input_tokens,
                    "output_tokens": response.usage.output_tokens,
                }
                
                return LLMResponse(content=content, usage=usage)
            
        except Exception as e:
            return LLMResponse(
                content="",
                success=False,
                error=f"LLM call failed: {str(e)}"
            )
    
    def _mock_llm_call(self, prompt: str, system_prompt: str = "") -> LLMResponse:
        """Mock LLM responses for testing."""
        # Simple keyword-based mock responses
        prompt_lower = prompt.lower()
        
        if "sql query:" in prompt_lower or "generate" in prompt_lower:
            # Mock SQL generation
            if "revenue" in prompt_lower or "sales" in prompt_lower:
                return LLMResponse("SELECT category, SUM(amount) as revenue FROM orders GROUP BY category ORDER BY revenue DESC LIMIT 10")
            elif "monthly" in prompt_lower or "month" in prompt_lower:
                return LLMResponse("SELECT DATE_TRUNC('month', order_date) as month, SUM(amount) as total FROM orders GROUP BY month ORDER BY month")
            elif "category" in prompt_lower or "group" in prompt_lower:
                return LLMResponse("SELECT category, COUNT(*) as count FROM orders GROUP BY category ORDER BY count DESC")
            else:
                return LLMResponse("SELECT * FROM orders LIMIT 100")
        
        elif "explain" in prompt_lower:
            # Mock SQL explanation
            return LLMResponse(
                "This query retrieves data from the orders table, grouping by category and calculating total revenue. "
                "It assumes the 'amount' column contains numeric values and 'category' contains valid categories. "
                "The results are ordered by revenue in descending order and limited to 10 rows."
            )
        
        elif "summarize" in prompt_lower or "summary" in prompt_lower:
            # Mock result summarization
            return LLMResponse(
                "The query returned 5 rows showing sales data by category. Electronics had the highest revenue at $1,299.99, "
                "followed by Clothing at $239.49. The data shows a clear preference for Electronics products, "
                "representing 65% of total sales. All categories show positive sales with no missing or null values."
            )
        
        else:
            return LLMResponse("Mock response for testing purposes.")


# Global LLM instance
_llm_instance: Optional[LLMIntegration] = None


def get_llm_instance() -> LLMIntegration:
    """Get or create global LLM instance."""
    global _llm_instance
    if _llm_instance is None:
        _llm_instance = LLMIntegration()
    return _llm_instance


async def generate_sql_from_nl(
    question: str,
    schema_metadata: Dict[str, TableMetadata],
    config: Optional[LLMConfig] = None
) -> str:
    """Generate SQL from natural language question using schema metadata.
    
    Args:
        question: Natural language question
        schema_metadata: Schema metadata from introspection
        config: Optional LLM configuration
        
    Returns:
        Generated SQL query
    """
    llm = get_llm_instance() if config is None else LLMIntegration(config)
    
    schema_context = llm._create_schema_context(schema_metadata)
    prompt = llm._create_sql_prompt(question, schema_context)
    
    response = await llm._call_llm(prompt)
    
    if not response.success:
        raise RuntimeError(f"SQL generation failed: {response.error}")
    
    # Clean up the response
    sql = response.content.strip()
    
    # Remove markdown code blocks if present
    if sql.startswith("```sql"):
        sql = sql[6:]
    if sql.startswith("```"):
        sql = sql[3:]
    if sql.endswith("```"):
        sql = sql[:-3]
    
    sql = sql.strip()
    
    # Basic validation
    if not sql.upper().startswith(("SELECT", "WITH")):
        raise ValueError(f"Generated SQL is not a SELECT query: {sql}")
    
    return sql


async def explain_sql(
    sql: str,
    schema_metadata: Dict[str, TableMetadata],
    config: Optional[LLMConfig] = None
) -> str:
    """Explain SQL query in natural language.
    
    Args:
        sql: SQL query to explain
        schema_metadata: Schema metadata for context
        config: Optional LLM configuration
        
    Returns:
        Natural language explanation
    """
    llm = get_llm_instance() if config is None else LLMIntegration(config)
    
    schema_context = llm._create_schema_context(schema_metadata)
    prompt = llm._create_explanation_prompt(sql, schema_context)
    
    response = await llm._call_llm(prompt)
    
    if not response.success:
        return f"Explanation generation failed: {response.error}"
    
    return response.content.strip()


async def summarize_results(
    rows: List[List[Any]],
    columns: List[str],
    config: Optional[LLMConfig] = None
) -> str:
    """Summarize query results in human-readable format.
    
    Args:
        rows: Query result rows
        columns: Column names
        config: Optional LLM configuration
        
    Returns:
        Human-readable summary
    """
    llm = get_llm_instance() if config is None else LLMIntegration(config)
    
    prompt = llm._create_summary_prompt(columns, rows)
    
    response = await llm._call_llm(prompt)
    
    if not response.success:
        return f"Summary generation failed: {response.error}"
    
    return response.content.strip()


async def generate_complete_response(
    question: str,
    schema_metadata: Dict[str, TableMetadata],
    rows: List[List[Any]],
    columns: List[str],
    config: Optional[LLMConfig] = None
) -> Dict[str, Any]:
    """Generate complete response with SQL, explanation, and summary.
    
    Args:
        question: Original question
        schema_metadata: Schema metadata
        rows: Query result rows
        columns: Column names
        config: Optional LLM configuration
        
    Returns:
        Complete response dictionary
    """
    # Generate SQL
    sql = await generate_sql_from_nl(question, schema_metadata, config)
    
    # Validate SQL
    validation = validate_sql(sql, schema_metadata)
    
    # Generate explanation
    explanation = await explain_sql(sql, schema_metadata, config)
    
    # Generate summary
    answer = await summarize_results(rows, columns, config)
    
    # Create warnings
    warnings = []
    if not validation["is_safe"]:
        warnings.extend(validation["warnings"])
    
    if len(rows) >= 1000:  # Assuming max_rows is 1000
        warnings.append("Results may be truncated due to row limit")
    
    # Check for data quality issues
    null_count = sum(1 for row in rows for cell in row if cell is None)
    if null_count > 0:
        warnings.append(f"Found {null_count} null values in results")
    
    return {
        "answer": answer,
        "generated_sql": validation["normalized_sql"],
        "explanation": explanation,
        "warnings": warnings,
    }


# Convenience functions for sync usage
def generate_sql_from_nl_sync(
    question: str,
    schema_metadata: Dict[str, TableMetadata],
    config: Optional[LLMConfig] = None
) -> str:
    """Synchronous wrapper for SQL generation."""
    return asyncio.run(generate_sql_from_nl(question, schema_metadata, config))


def explain_sql_sync(
    sql: str,
    schema_metadata: Dict[str, TableMetadata],
    config: Optional[LLMConfig] = None
) -> str:
    """Synchronous wrapper for SQL explanation."""
    return asyncio.run(explain_sql(sql, schema_metadata, config))


def summarize_results_sync(
    rows: List[List[Any]],
    columns: List[str],
    config: Optional[LLMConfig] = None
) -> str:
    """Synchronous wrapper for result summarization."""
    return asyncio.run(summarize_results(rows, columns, config))


# Demo and testing functions
if __name__ == "__main__":
    """Demo the LLM integration with sample data."""
    import asyncio
    from sqlalchemy import create_engine
    from .schema_inference import introspect_schema
    from .sql_utils import execute_safe_sql
    from .chart_suggestions import suggest_charts_from_data
    
    async def demo_llm_integration():
        """Demonstrate LLM integration workflow."""
        print("LLM Integration Demo")
        print("=" * 50)
        
        # Create sample database
        engine = create_engine("sqlite:///:memory:")
        
        with engine.connect() as conn:
            # Create sample tables
            conn.execute("""
                CREATE TABLE orders (
                    id INTEGER PRIMARY KEY,
                    order_date TEXT,
                    category TEXT,
                    amount REAL,
                    customer_name TEXT
                )
            """)
            
            conn.execute("""
                INSERT INTO orders VALUES 
                (1, '2024-01-01', 'Electronics', 299.99, 'Alice Smith'),
                (2, '2024-01-02', 'Clothing', 89.50, 'Bob Jones'),
                (3, '2024-01-03', 'Electronics', 199.99, 'Carol Brown'),
                (4, '2024-01-04', 'Books', 24.99, 'David Wilson'),
                (5, '2024-01-05', 'Clothing', 149.99, 'Eve Davis')
            """)
            
            conn.commit()
        
        # Introspect schema
        schema = introspect_schema(engine)
        
        # Test questions
        questions = [
            "Show me total revenue by category",
            "What are the monthly sales trends?",
            "Which customers have the highest spending?",
        ]
        
        for question in questions:
            print(f"\nQuestion: {question}")
            print("-" * 30)
            
            try:
                # Generate SQL
                sql = await generate_sql_from_nl(question, schema)
                print(f"Generated SQL: {sql}")
                
                # Validate SQL
                validation = validate_sql(sql, schema)
                print(f"Validation: {'✓ Safe' if validation['is_safe'] else '✗ Unsafe'}")
                
                if validation['warnings']:
                    print(f"Warnings: {validation['warnings']}")
                
                if validation['is_safe']:
                    # Execute SQL
                    with engine.connect() as conn:
                        columns, rows = execute_safe_sql(conn, sql, max_rows=100)
                    
                    print(f"Results: {len(rows)} rows, {len(columns)} columns")
                    
                    # Generate explanation
                    explanation = await explain_sql(sql, schema)
                    print(f"Explanation: {explanation}")
                    
                    # Generate summary
                    answer = await summarize_results(rows, columns)
                    print(f"Summary: {answer}")
                    
                    # Suggest charts
                    charts = suggest_charts_from_data(columns, rows)
                    print(f"Suggested charts: {len(charts)}")
                    for chart in charts[:2]:  # Show first 2
                        print(f"  - {chart['type']}: {chart}")
                
            except Exception as e:
                print(f"Error: {e}")
        
        print(f"\n{'='*50}")
        print("Demo completed successfully!")
    
    # Run the demo
    asyncio.run(demo_llm_integration())
