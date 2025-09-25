"""Chart suggestion utilities for AI Data Agent.

This module analyzes table data and suggests appropriate chart types
based on column types and data patterns.
"""

from __future__ import annotations

import math
from collections import Counter
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .schema_inference import TableMetadata


class ChartSuggestion:
    """A suggested chart configuration."""
    
    def __init__(
        self,
        chart_type: str,
        x_column: Optional[str] = None,
        y_columns: List[str] = None,
        group_by: Optional[str] = None,
        notes: str = "",
        confidence: float = 0.0,
    ):
        self.chart_type = chart_type
        self.x_column = x_column
        self.y_columns = y_columns or []
        self.group_by = group_by
        self.notes = notes
        self.confidence = confidence  # 0.0 to 1.0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "type": self.chart_type,
            "x": self.x_column,
            "y": self.y_columns,
            "group_by": self.group_by,
            "notes": self.notes,
            "confidence": self.confidence,
        }


def analyze_column_distribution(values: List[Any]) -> Dict[str, Any]:
    """Analyze the distribution of values in a column.
    
    Args:
        values: List of values from the column
        
    Returns:
        Dictionary with distribution statistics
    """
    non_null_values = [v for v in values if v is not None]
    
    if not non_null_values:
        return {"type": "empty", "unique_count": 0, "total_count": len(values)}
    
    unique_count = len(set(non_null_values))
    total_count = len(values)
    
    # Check if numeric
    numeric_values = []
    for v in non_null_values:
        if isinstance(v, (int, float)):
            numeric_values.append(float(v))
        elif isinstance(v, str):
            try:
                numeric_values.append(float(v.replace(',', '').replace('$', '')))
            except (ValueError, AttributeError):
                pass
    
    if numeric_values:
        return {
            "type": "numeric",
            "unique_count": unique_count,
            "total_count": total_count,
            "min": min(numeric_values),
            "max": max(numeric_values),
            "mean": sum(numeric_values) / len(numeric_values),
            "is_continuous": unique_count > 10,
        }
    
    # Check if date-like
    date_count = 0
    for v in non_null_values:
        if isinstance(v, str) and len(v) >= 8 and ('-' in v or '/' in v):
            date_count += 1
    
    if date_count > len(non_null_values) * 0.8:
        return {
            "type": "date",
            "unique_count": unique_count,
            "total_count": total_count,
            "is_continuous": True,
        }
    
    # Categorical
    return {
        "type": "categorical",
        "unique_count": unique_count,
        "total_count": total_count,
        "is_continuous": False,
        "top_values": dict(Counter(non_null_values).most_common(5)),
    }


def suggest_time_series_charts(table: TableMetadata) -> List[ChartSuggestion]:
    """Suggest time series charts (line charts with time on x-axis).
    
    Args:
        table: Table metadata
        
    Returns:
        List of chart suggestions
    """
    suggestions = []
    
    # Find date columns
    date_columns = [col for col in table.columns if col.inferred_type == 'date']
    numeric_columns = [col for col in table.columns if col.inferred_type == 'numeric']
    categorical_columns = [col for col in table.columns if col.inferred_type == 'categorical']
    
    if not date_columns or not numeric_columns:
        return suggestions
    
    # Use first date column as x-axis
    x_col = date_columns[0].normalized_name
    
    # Group by categorical if available
    if categorical_columns:
        group_col = categorical_columns[0].normalized_name
        
        # Create line chart with multiple series
        y_cols = [col.normalized_name for col in numeric_columns[:3]]  # Max 3 series
        
        suggestion = ChartSuggestion(
            chart_type="line",
            x_column=x_col,
            y_columns=y_cols,
            group_by=group_col,
            notes=f"Time series grouped by {group_col}",
            confidence=0.9,
        )
        suggestions.append(suggestion)
    else:
        # Single series line chart
        for y_col in numeric_columns[:2]:  # Max 2 series
            suggestion = ChartSuggestion(
                chart_type="line",
                x_column=x_col,
                y_columns=[y_col.normalized_name],
                notes=f"Time series of {y_col.normalized_name}",
                confidence=0.8,
            )
            suggestions.append(suggestion)
    
    return suggestions


def suggest_categorical_charts(table: TableMetadata) -> List[ChartSuggestion]:
    """Suggest charts for categorical data (bar, pie charts).
    
    Args:
        table: Table metadata
        
    Returns:
        List of chart suggestions
    """
    suggestions = []
    
    categorical_columns = [col for col in table.columns if col.inferred_type == 'categorical']
    numeric_columns = [col for col in table.columns if col.inferred_type == 'numeric']
    
    if not categorical_columns:
        return suggestions
    
    # Bar charts for categorical vs numeric
    for cat_col in categorical_columns:
        if numeric_columns:
            # Bar chart with numeric values
            y_col = numeric_columns[0].normalized_name
            
            suggestion = ChartSuggestion(
                chart_type="bar",
                x_column=cat_col.normalized_name,
                y_columns=[y_col],
                notes=f"Bar chart: {cat_col.normalized_name} vs {y_col}",
                confidence=0.8,
            )
            suggestions.append(suggestion)
        else:
            # Pie chart for categorical distribution
            suggestion = ChartSuggestion(
                chart_type="pie",
                x_column=cat_col.normalized_name,
                y_columns=[],
                notes=f"Distribution of {cat_col.normalized_name}",
                confidence=0.7,
            )
            suggestions.append(suggestion)
    
    return suggestions


def suggest_distribution_charts(table: TableMetadata) -> List[ChartSuggestion]:
    """Suggest distribution charts (histogram, box plot).
    
    Args:
        table: Table metadata
        
    Returns:
        List of chart suggestions
    """
    suggestions = []
    
    numeric_columns = [col for col in table.columns if col.inferred_type == 'numeric']
    
    for num_col in numeric_columns:
        # Analyze distribution
        col_data = []
        col_idx = table.columns.index(num_col)
        for row in table.sample_rows:
            if col_idx < len(row):
                col_data.append(row[col_idx])
        
        distribution = analyze_column_distribution(col_data)
        
        if distribution.get("is_continuous", False):
            suggestion = ChartSuggestion(
                chart_type="histogram",
                x_column=num_col.normalized_name,
                y_columns=[],
                notes=f"Distribution of {num_col.normalized_name}",
                confidence=0.8,
            )
            suggestions.append(suggestion)
    
    return suggestions


def suggest_correlation_charts(table: TableMetadata) -> List[ChartSuggestion]:
    """Suggest correlation/scatter plots.
    
    Args:
        table: Table metadata
        
    Returns:
        List of chart suggestions
    """
    suggestions = []
    
    numeric_columns = [col for col in table.columns if col.inferred_type == 'numeric']
    
    if len(numeric_columns) >= 2:
        # Scatter plot for first two numeric columns
        x_col = numeric_columns[0].normalized_name
        y_col = numeric_columns[1].normalized_name
        
        suggestion = ChartSuggestion(
            chart_type="scatter",
            x_column=x_col,
            y_columns=[y_col],
            notes=f"Correlation: {x_col} vs {y_col}",
            confidence=0.7,
        )
        suggestions.append(suggestion)
    
    return suggestions


def suggest_charts(table: TableMetadata) -> List[ChartSuggestion]:
    """Suggest appropriate charts for a table.
    
    Args:
        table: Table metadata
        
    Returns:
        List of chart suggestions ordered by confidence
    """
    all_suggestions = []
    
    # Time series charts (highest priority)
    all_suggestions.extend(suggest_time_series_charts(table))
    
    # Categorical charts
    all_suggestions.extend(suggest_categorical_charts(table))
    
    # Distribution charts
    all_suggestions.extend(suggest_distribution_charts(table))
    
    # Correlation charts
    all_suggestions.extend(suggest_correlation_charts(table))
    
    # Sort by confidence (highest first)
    all_suggestions.sort(key=lambda x: x.confidence, reverse=True)
    
    # Return top 5 suggestions
    return all_suggestions[:5]


def suggest_charts_from_data(
    columns: List[str],
    rows: List[List[Any]],
    column_types: Optional[Dict[str, str]] = None,
) -> List[Dict[str, Any]]:
    """Suggest charts from raw data (convenience function).
    
    Args:
        columns: Column names
        rows: Data rows
        column_types: Optional mapping of column names to types
        
    Returns:
        List of chart suggestion dictionaries
    """
    # Create mock table metadata
    from .schema_inference import ColumnMetadata, TableMetadata
    
    col_metadata = []
    for i, col_name in enumerate(columns):
        col_type = column_types.get(col_name, 'text') if column_types else 'text'
        col_values = [row[i] for row in rows if i < len(row)]
        
        column = ColumnMetadata(
            original_name=col_name,
            normalized_name=col_name,
            inferred_type=col_type,
            sample_values=col_values,
        )
        col_metadata.append(column)
    
    table = TableMetadata(
        table_name="temp",
        columns=col_metadata,
        sample_rows=rows,
    )
    
    suggestions = suggest_charts(table)
    return [s.to_dict() for s in suggestions]


# Demo/test functions
if __name__ == "__main__":
    """Demo chart suggestions with sample data."""
    from .schema_inference import ColumnMetadata, TableMetadata
    
    # Create sample table metadata
    columns = [
        ColumnMetadata("date", "date", "date", ["2024-01-01", "2024-01-02", "2024-01-03"]),
        ColumnMetadata("category", "category", "categorical", ["A", "B", "A"]),
        ColumnMetadata("sales", "sales", "numeric", [100.0, 150.0, 200.0]),
        ColumnMetadata("profit", "profit", "numeric", [20.0, 30.0, 40.0]),
    ]
    
    table = TableMetadata(
        table_name="sales_data",
        columns=columns,
        sample_rows=[
            ["2024-01-01", "A", 100.0, 20.0],
            ["2024-01-02", "B", 150.0, 30.0],
            ["2024-01-03", "A", 200.0, 40.0],
        ],
    )
    
    print("Chart Suggestions Demo:")
    print("=" * 50)
    
    suggestions = suggest_charts(table)
    
    for i, suggestion in enumerate(suggestions, 1):
        print(f"\n{i}. {suggestion.chart_type.upper()} Chart")
        print(f"   X-axis: {suggestion.x_column}")
        print(f"   Y-axis: {suggestion.y_columns}")
        print(f"   Group by: {suggestion.group_by}")
        print(f"   Notes: {suggestion.notes}")
        print(f"   Confidence: {suggestion.confidence:.1%}")
    
    print(f"\nJSON Output:")
    print([s.to_dict() for s in suggestions])
