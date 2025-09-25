# LLM Integration Module

This module provides comprehensive LLM integration for the AI Data Agent backend, enabling natural language to SQL generation, query explanation, and result summarization.

## Features

### 🧠 **Core LLM Functions**
- **SQL Generation**: Convert natural language questions to safe SQL queries
- **SQL Explanation**: Explain generated SQL and identify assumptions
- **Result Summarization**: Create human-readable summaries of query results
- **Complete Workflow**: End-to-end processing from question to response

### 🔧 **Configuration & Providers**
- **Multiple LLM Providers**: OpenAI, Anthropic, and custom endpoints
- **Mock Mode**: Test without API keys using intelligent mock responses
- **Async Support**: Full async/await support for production use
- **Configurable**: Temperature, max tokens, model selection

### 🛡️ **Safety & Validation**
- **SQL Safety**: Only generates SELECT queries, blocks DDL/DML
- **Schema Awareness**: Uses actual database schema for accurate queries
- **Error Handling**: Comprehensive error handling and fallbacks
- **Validation**: Integrates with existing SQL validation utilities

## Quick Start

### Basic Usage

```python
from app.llm_integration import generate_sql_from_nl, explain_sql, summarize_results

# Generate SQL from natural language
sql = await generate_sql_from_nl("Show me revenue by category", schema_metadata)

# Explain the generated SQL
explanation = await explain_sql(sql, schema_metadata)

# Summarize query results
summary = await summarize_results(rows, columns)
```

### Complete Workflow

```python
from app.llm_integration import generate_complete_response

# Generate complete response
response = await generate_complete_response(
    question="Show me monthly sales trends",
    schema_metadata=schema,
    rows=query_results,
    columns=column_names
)

# Response includes:
# - answer: Human-readable summary
# - generated_sql: Safe SQL query
# - explanation: SQL explanation
# - warnings: Data quality warnings
```

## Configuration

### Environment Variables

```bash
# LLM Configuration
OPENAI_API_KEY=your_openai_key
LLM_BASE_URL=https://api.openai.com/v1  # Optional custom endpoint
LLM_MOCK=1  # Set to 0 to use real LLM

# Model Configuration
LLM_MODEL=gpt-4o
LLM_MAX_TOKENS=2000
LLM_TEMPERATURE=0.1
```

### Custom Configuration

```python
from app.llm_integration import LLMConfig, LLMIntegration

# Custom OpenAI config
config = LLMConfig(
    provider="openai",
    model="gpt-4o",
    api_key="your-key",
    max_tokens=2000,
    temperature=0.1,
    mock_mode=False
)

llm = LLMIntegration(config)
sql = await llm.generate_sql_from_nl(question, schema)
```

## API Reference

### Core Functions

#### `generate_sql_from_nl(question, schema_metadata, config=None)`
Generate SQL from natural language question.

**Parameters:**
- `question` (str): Natural language question
- `schema_metadata` (Dict[str, TableMetadata]): Database schema
- `config` (LLMConfig, optional): LLM configuration

**Returns:**
- `str`: Generated SQL query

**Example:**
```python
sql = await generate_sql_from_nl(
    "Show me total revenue by category",
    schema_metadata
)
# Returns: "SELECT category, SUM(amount) as revenue FROM orders GROUP BY category"
```

#### `explain_sql(sql, schema_metadata, config=None)`
Explain SQL query in natural language.

**Parameters:**
- `sql` (str): SQL query to explain
- `schema_metadata` (Dict[str, TableMetadata]): Database schema
- `config` (LLMConfig, optional): LLM configuration

**Returns:**
- `str`: Natural language explanation

**Example:**
```python
explanation = await explain_sql(
    "SELECT category, SUM(amount) as revenue FROM orders GROUP BY category",
    schema_metadata
)
# Returns: "This query groups orders by category and calculates total revenue..."
```

#### `summarize_results(rows, columns, config=None)`
Summarize query results in human-readable format.

**Parameters:**
- `rows` (List[List[Any]]): Query result rows
- `columns` (List[str]): Column names
- `config` (LLMConfig, optional): LLM configuration

**Returns:**
- `str`: Human-readable summary

**Example:**
```python
summary = await summarize_results(
    [["Electronics", 1299.99], ["Clothing", 239.49]],
    ["category", "revenue"]
)
# Returns: "The data shows Electronics generated $1,299.99 in revenue..."
```

### Advanced Functions

#### `generate_complete_response(question, schema_metadata, rows, columns, config=None)`
Generate complete response with all components.

**Parameters:**
- `question` (str): Original question
- `schema_metadata` (Dict[str, TableMetadata]): Database schema
- `rows` (List[List[Any]]): Query results
- `columns` (List[str]): Column names
- `config` (LLMConfig, optional): LLM configuration

**Returns:**
- `Dict[str, Any]`: Complete response dictionary

**Response Format:**
```python
{
    "answer": "Human-readable summary",
    "generated_sql": "SELECT ...",
    "explanation": "SQL explanation",
    "warnings": ["Data quality warnings"]
}
```

## Mock Mode

The module includes intelligent mock mode for testing without API keys:

```python
# Enable mock mode
config = LLMConfig(mock_mode=True)

# Mock responses are generated based on question keywords
sql = await generate_sql_from_nl("Show revenue by category", schema, config)
# Returns: "SELECT category, SUM(amount) as revenue FROM orders GROUP BY category"
```

### Mock Response Patterns

- **Revenue/Sales questions**: Returns aggregation queries
- **Monthly/Time questions**: Returns time-based queries
- **Category/Group questions**: Returns grouping queries
- **Customer questions**: Returns customer-focused queries

## Integration with FastAPI

### Endpoint Integration

```python
from fastapi import Depends, HTTPException
from app.llm_integration import generate_complete_response
from app.db import get_connection

@app.post("/api/query")
async def query_endpoint(
    question: str,
    conn = Depends(get_connection)
):
    try:
        # Get schema
        schema = await discover_schema(conn)
        
        # Generate SQL
        sql = await generate_sql_from_nl(question, schema)
        
        # Execute query
        columns, rows = await execute_safe_sql(conn, sql)
        
        # Generate complete response
        response = await generate_complete_response(
            question, schema, rows, columns
        )
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

### Frontend JSON Structure

The module generates responses that match the expected frontend format:

```json
{
    "answer": "Monthly revenue for categories A and B is shown below...",
    "tables": [{
        "name": "monthly_rev",
        "columns": ["month", "category", "revenue"],
        "rows": [["2024-01", "A", 12345]]
    }],
    "charts": [{
        "type": "line",
        "data": {
            "labels": ["2024-01"],
            "series": [{"name": "A", "data": [12345]}]
        }
    }],
    "generated_sql": "SELECT date_trunc('month', order_date) as month...",
    "explanation": "Aggregated by month. Note: category column had trailing spaces...",
    "warnings": []
}
```

## Error Handling

### Common Error Scenarios

1. **Invalid Questions**: Empty or malformed questions
2. **Schema Issues**: Missing or invalid schema metadata
3. **LLM Failures**: API errors, rate limits, timeouts
4. **SQL Validation**: Unsafe or invalid generated SQL

### Error Response Format

```python
{
    "success": False,
    "error": "Error message",
    "warnings": ["Warning messages"]
}
```

## Testing

### Run Test Suite

```bash
# Run all tests
python -m app.llm_examples

# Run specific tests
python -c "
import asyncio
from app.llm_examples import test_sql_generation
asyncio.run(test_sql_generation())
"
```

### Test Coverage

- SQL generation with various question types
- SQL explanation for different query patterns
- Result summarization with different data types
- Error handling scenarios
- Mock mode functionality
- Frontend integration

## Production Considerations

### Performance
- Use connection pooling for database connections
- Implement caching for common queries
- Set appropriate timeouts and retry logic
- Monitor LLM usage and costs

### Security
- Never hardcode API keys
- Use environment variables for configuration
- Validate all inputs before processing
- Implement rate limiting

### Monitoring
- Log all LLM calls and responses
- Monitor API usage and costs
- Track query success/failure rates
- Set up alerts for errors

## Dependencies

```bash
# Required packages
pip install openai anthropic sqlalchemy aiosqlite

# Optional packages for additional providers
pip install google-generativeai  # For Google Gemini
pip install cohere  # For Cohere
```

## File Structure

```
app/
├── llm_integration.py    # Main LLM integration module
├── llm_examples.py       # Test cases and examples
├── README_LLM.md         # This documentation
└── ...
```

## Examples

See `app/llm_examples.py` for comprehensive examples including:
- Basic usage patterns
- Advanced configuration
- Error handling
- Frontend integration
- Complete workflows

The module is production-ready and integrates seamlessly with the existing AI Data Agent backend.
