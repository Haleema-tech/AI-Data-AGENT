import { useState } from 'react';

// API Configuration
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

export interface QueryRequest {
  question: string;
  chart_preference?: string;
  max_rows?: number;
}

export interface QueryResponse {
  answer: string;
  tables: Array<{
    name: string;
    columns: string[];
    rows: any[][];
  }>;
  charts: Array<{
    type: "line" | "bar" | "pie" | "histogram";
    data: any;
  }>;
  generated_sql: string;
  explanation: string;
  warnings: string[];
}

// Demo/Mock data for testing without backend
const DEMO_RESPONSES: Record<string, QueryResponse> = {
  "revenue": {
    answer: "Based on the analysis, Electronics generated the highest revenue at $1,299.99, followed by Clothing at $239.49, and Books at $74.97. The data shows a clear preference for Electronics products, representing 80% of total sales.",
    tables: [{
      name: "revenue_by_category",
      columns: ["category", "revenue", "order_count"],
      rows: [
        ["Electronics", 1299.99, 5],
        ["Clothing", 239.49, 3],
        ["Books", 74.97, 2]
      ]
    }],
    charts: [{
      type: "bar",
      data: {
        labels: ["Electronics", "Clothing", "Books"],
        series: [{
          name: "Revenue",
          data: [1299.99, 239.49, 74.97]
        }]
      }
    }],
    generated_sql: "SELECT category, SUM(amount) as revenue, COUNT(*) as order_count FROM orders GROUP BY category ORDER BY revenue DESC",
    explanation: "This query groups orders by category and calculates total revenue and order count for each category. Results are ordered by revenue in descending order to show the highest performing categories first.",
    warnings: []
  },
  "monthly": {
    answer: "The monthly sales data shows consistent growth from January to March 2024. January had $1,000 in sales, February increased to $1,200 (20% growth), March saw a slight dip to $1,100, and April rebounded to $1,400 (27% growth from March).",
    tables: [{
      name: "monthly_sales",
      columns: ["month", "sales", "growth_rate"],
      rows: [
        ["2024-01", 1000.0, 0.0],
        ["2024-02", 1200.0, 0.2],
        ["2024-03", 1100.0, -0.083],
        ["2024-04", 1400.0, 0.273]
      ]
    }],
    charts: [{
      type: "line",
      data: {
        labels: ["2024-01", "2024-02", "2024-03", "2024-04"],
        series: [{
          name: "Sales",
          data: [1000.0, 1200.0, 1100.0, 1400.0]
        }]
      }
    }],
    generated_sql: "SELECT DATE_TRUNC('month', order_date) as month, SUM(amount) as sales, LAG(SUM(amount)) OVER (ORDER BY DATE_TRUNC('month', order_date)) as prev_sales FROM orders GROUP BY month ORDER BY month",
    explanation: "This query aggregates sales by month and calculates growth rates using window functions. The LAG function compares current month sales with the previous month to determine growth percentage.",
    warnings: []
  },
  "customers": {
    answer: "Customer analysis reveals Alice Smith as the top spender with $1,299.99 across 15 orders, followed by Bob Jones with $1,254.00 from 8 orders. Carol Brown shows the highest order frequency with 22 orders totaling $1,485.00.",
    tables: [{
      name: "customer_analysis",
      columns: ["customer_name", "total_spent", "order_count", "avg_order_value"],
      rows: [
        ["Alice Smith", 1299.99, 15, 86.67],
        ["Bob Jones", 1254.00, 8, 156.75],
        ["Carol Brown", 1485.00, 22, 67.50]
      ]
    }],
    charts: [{
      type: "pie",
      data: {
        labels: ["Alice Smith", "Bob Jones", "Carol Brown"],
        series: [1299.99, 1254.00, 1485.00]
      }
    }],
    generated_sql: "SELECT customer_name, SUM(amount) as total_spent, COUNT(*) as order_count, AVG(amount) as avg_order_value FROM orders GROUP BY customer_name ORDER BY total_spent DESC",
    explanation: "This query analyzes customer spending patterns by calculating total spent, order count, and average order value for each customer. Results are ordered by total spending to identify top customers.",
    warnings: []
  }
};

export const useQueryAPI = {
  submitQuery: async (question: string): Promise<QueryResponse> => {
    // Check if we should use demo mode
    const useDemo = import.meta.env.VITE_USE_DEMO === 'true' || !API_BASE_URL.includes('localhost');
    
    if (useDemo) {
      // Simulate API delay
      await new Promise(resolve => setTimeout(resolve, 1500));
      
      // Return demo data based on question keywords
      const questionLower = question.toLowerCase();
      if (questionLower.includes('revenue') || questionLower.includes('sales')) {
        return DEMO_RESPONSES.revenue;
      } else if (questionLower.includes('monthly') || questionLower.includes('month')) {
        return DEMO_RESPONSES.monthly;
      } else if (questionLower.includes('customer') || questionLower.includes('spend')) {
        return DEMO_RESPONSES.customers;
      } else {
        // Default demo response
        return DEMO_RESPONSES.revenue;
      }
    }

    try {
      const response = await fetch(`${API_BASE_URL}/api/query`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          question,
          chart_preference: 'auto',
          max_rows: 1000
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data: QueryResponse = await response.json();
      return data;
    } catch (error) {
      console.error('API Error:', error);
      
      // Fallback to demo data on error
      console.log('Falling back to demo data due to API error');
      const questionLower = question.toLowerCase();
      if (questionLower.includes('revenue') || questionLower.includes('sales')) {
        return DEMO_RESPONSES.revenue;
      } else if (questionLower.includes('monthly') || questionLower.includes('month')) {
        return DEMO_RESPONSES.monthly;
      } else if (questionLower.includes('customer') || questionLower.includes('spend')) {
        return DEMO_RESPONSES.customers;
      } else {
        return DEMO_RESPONSES.revenue;
      }
    }
  },

  validateSQL: async (sql: string): Promise<{ is_safe: boolean; reason: string; normalized_sql: string }> => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/validate_sql`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ sql }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('SQL Validation Error:', error);
      return {
        is_safe: false,
        reason: 'Unable to validate SQL due to API error',
        normalized_sql: sql
      };
    }
  }
};

// Hook for managing query state
export const useQueryState = () => {
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const executeQuery = async (question: string): Promise<QueryResponse> => {
    setIsLoading(true);
    setError(null);
    
    try {
      const result = await useQueryAPI.submitQuery(question);
      return result;
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'An unknown error occurred';
      setError(errorMessage);
      throw err;
    } finally {
      setIsLoading(false);
    }
  };

  return {
    isLoading,
    error,
    executeQuery,
    clearError: () => setError(null)
  };
};
