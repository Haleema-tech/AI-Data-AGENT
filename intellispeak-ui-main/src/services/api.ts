// API service layer for connecting to Python backend
// These are placeholder functions that can be easily connected to a real backend

export interface QueryRequest {
  query: string;
  userId?: string;
  sessionId?: string;
}

export interface QueryResponse {
  id: string;
  answer: string;
  confidence: number;
  chartData?: any[];
  chartType?: "bar" | "line" | "pie";
  tableData?: any[];
  timestamp: string;
  processingTime: number;
}

export interface HistoryItem {
  id: string;
  query: string;
  answer: string;
  timestamp: string;
  type: "analysis" | "report" | "insight";
}

// Simulate API delay
const simulateDelay = (ms: number) => new Promise(resolve => setTimeout(resolve, ms));

// Mock responses for demo purposes
const mockResponses = [
  {
    answer: "Based on our analysis of Q4 data, your top performing products are: Mobile App Premium subscriptions (35% of revenue), Enterprise Software licenses (28% of revenue), and Cloud Storage plans (22% of revenue). The mobile app segment shows particularly strong growth with a 45% increase compared to last quarter.",
    chartType: "bar" as const,
    confidence: 0.92
  },
  {
    answer: "Customer satisfaction has shown a positive trend over the past 6 months, increasing from 7.2/10 to 8.4/10. The biggest improvements were in response time (up 23%) and product quality ratings (up 18%). However, pricing satisfaction has remained relatively stable.",
    chartType: "line" as const,
    confidence: 0.88
  },
  {
    answer: "Revenue breakdown by region shows North America leading with 42% of total revenue, followed by Europe at 31%, Asia Pacific at 19%, and other regions at 8%. North America and Asia Pacific show the strongest growth rates this quarter.",
    chartType: "pie" as const,
    confidence: 0.95
  }
];

export const apiService = {
  // Submit a query to the AI backend
  async submitQuery(request: QueryRequest): Promise<QueryResponse> {
    console.log('Submitting query to backend:', request);
    
    // Simulate processing delay
    await simulateDelay(2000 + Math.random() * 1000);
    
    // Mock response - replace with actual API call
    const mockResponse = mockResponses[Math.floor(Math.random() * mockResponses.length)];
    
    return {
      id: `query_${Date.now()}`,
      answer: mockResponse.answer,
      confidence: mockResponse.confidence,
      chartType: mockResponse.chartType,
      timestamp: new Date().toLocaleString(),
      processingTime: Math.round(1500 + Math.random() * 1000)
    };
    
    // TODO: Replace with actual API call
    /*
    const response = await fetch('/api/query', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });
    
    if (!response.ok) {
      throw new Error(`API request failed: ${response.statusText}`);
    }
    
    return await response.json();
    */
  },

  // Get query history
  async getHistory(userId?: string): Promise<HistoryItem[]> {
    console.log('Fetching query history for user:', userId);
    
    await simulateDelay(500);
    
    // Mock history data - replace with actual API call
    return [
      {
        id: "1",
        query: "What are our top performing products this quarter?",
        answer: "Based on our Q4 analysis, Mobile App Premium leads with 35% revenue share...",
        timestamp: "2 hours ago",
        type: "analysis"
      },
      {
        id: "2",
        query: "Show me customer satisfaction trends over the last 6 months",
        answer: "Customer satisfaction improved from 7.2 to 8.4 over 6 months...",
        timestamp: "1 day ago",
        type: "report"
      }
    ];
    
    // TODO: Replace with actual API call
    /*
    const response = await fetch(`/api/history${userId ? `?userId=${userId}` : ''}`);
    return await response.json();
    */
  },

  // Health check for backend connection
  async healthCheck(): Promise<{ status: string; version: string }> {
    console.log('Checking backend health...');
    
    await simulateDelay(200);
    
    return {
      status: 'healthy',
      version: '1.0.0'
    };
    
    // TODO: Replace with actual API call
    /*
    const response = await fetch('/api/health');
    return await response.json();
    */
  }
};