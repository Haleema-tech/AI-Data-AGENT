import { useState, useEffect } from "react";
import { Header } from "@/components/Header";
import { QueryInput } from "@/components/QueryInput";
import { AnswerCard } from "@/components/AnswerCard";
import { TableDisplay } from "@/components/TableDisplay";
import { ChartDisplay } from "@/components/ChartDisplay";
import { HistorySidebar } from "@/components/HistorySidebar";
import { MobileMenu } from "@/components/MobileMenu";
import { useQueryAPI } from "@/hooks/useQueryAPI";
import { useToast } from "@/hooks/use-toast";

interface HistoryItem {
  id: string;
  query: string;
  timestamp: string;
  response: QueryResponse;
}

interface QueryResponse {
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

const Index = () => {
  const [history, setHistory] = useState<HistoryItem[]>([]);
  const [selectedHistoryId, setSelectedHistoryId] = useState<string>();
  const [currentResponse, setCurrentResponse] = useState<QueryResponse | null>(null);
  const { toast } = useToast();

  // Load history from localStorage on mount
  useEffect(() => {
    const savedHistory = localStorage.getItem('queryHistory');
    if (savedHistory) {
      try {
        setHistory(JSON.parse(savedHistory));
      } catch (error) {
        console.error('Failed to load query history:', error);
      }
    }
  }, []);

  // Save history to localStorage whenever it changes
  useEffect(() => {
    localStorage.setItem('queryHistory', JSON.stringify(history));
  }, [history]);

  const handleQuerySubmit = async (query: string) => {
    try {
      const response = await useQueryAPI.submitQuery(query);
      setCurrentResponse(response);
      
      // Add to history
      const historyItem: HistoryItem = {
        id: Date.now().toString(),
        query,
        timestamp: new Date().toLocaleString(),
        response
      };
      setHistory(prev => [historyItem, ...prev.slice(0, 49)]); // Keep last 50 queries
      
      toast({
        title: "Query processed successfully",
        description: "Analysis completed successfully",
      });
    } catch (error) {
      toast({
        title: "Error processing query",
        description: error instanceof Error ? error.message : "Please try again later.",
        variant: "destructive",
      });
      console.error('Query submission error:', error);
    }
  };

  const handleHistorySelect = (item: HistoryItem) => {
    setSelectedHistoryId(item.id);
    setCurrentResponse(item.response);
    toast({
      title: "Historical query selected",
      description: "Loading previous analysis...",
    });
  };

  const handleClearHistory = () => {
    setHistory([]);
    setSelectedHistoryId(undefined);
    toast({
      title: "History cleared",
      description: "All query history has been removed",
    });
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="flex gap-8">
          {/* History Sidebar - Desktop */}
          <div className="hidden lg:block w-80 flex-shrink-0">
            <HistorySidebar 
              history={history}
              onSelectItem={handleHistorySelect}
              selectedId={selectedHistoryId}
              onClearHistory={handleClearHistory}
            />
          </div>
          
          {/* Main Content */}
          <div className="flex-1 space-y-8">
            {/* Mobile Menu */}
            <div className="lg:hidden flex justify-between items-center mb-4">
              <h1 className="text-xl font-semibold text-gray-900">AI Data Agent</h1>
              <MobileMenu
                history={history}
                onSelectItem={handleHistorySelect}
                selectedId={selectedHistoryId}
                onClearHistory={handleClearHistory}
              />
            </div>

            <QueryInput onSubmit={handleQuerySubmit} />
            
            {currentResponse && (
              <div className="space-y-6">
                {/* Answer Card */}
                <AnswerCard 
                  answer={currentResponse.answer}
                  warnings={currentResponse.warnings}
                  explanation={currentResponse.explanation}
                  generatedSQL={currentResponse.generated_sql}
                />
                
                {/* Charts */}
                {currentResponse.charts.length > 0 && (
                  <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
                    {currentResponse.charts.map((chart, index) => (
                      <ChartDisplay
                        key={index}
                        type={chart.type}
                        data={chart.data}
                        title={`Chart ${index + 1}`}
                      />
                    ))}
                  </div>
                )}
                
                {/* Tables */}
                {currentResponse.tables.map((table, index) => (
                  <TableDisplay
                    key={index}
                    table={table}
                    title={table.name}
                  />
                ))}
              </div>
            )}
            
            {!currentResponse && (
              <div className="text-center py-12">
                <div className="w-24 h-24 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-full flex items-center justify-center mx-auto mb-6">
                  <span className="text-2xl font-bold text-white">AI</span>
                </div>
                <h2 className="text-2xl font-semibold text-gray-900 mb-2">Ready to analyze your data</h2>
                <p className="text-gray-600 max-w-md mx-auto">
                  Ask any business question and get AI-powered insights with visualizations and detailed analysis.
                </p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default Index;
