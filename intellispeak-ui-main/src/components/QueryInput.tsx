import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { Card, CardContent } from "@/components/ui/card";
import { Send, Sparkles, Loader2 } from "lucide-react";

interface QueryInputProps {
  onSubmit: (query: string) => void;
}

export const QueryInput = ({ onSubmit }: QueryInputProps) => {
  const [query, setQuery] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async () => {
    if (query.trim() && !isLoading) {
      setIsLoading(true);
      try {
        await onSubmit(query.trim());
        setQuery("");
      } finally {
        setIsLoading(false);
      }
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  const exampleQueries = [
    "Show me revenue by category",
    "What are the monthly sales trends?",
    "Which customers spent the most?",
    "How many orders were placed each month?"
  ];

  const handleExampleClick = (exampleQuery: string) => {
    setQuery(exampleQuery);
  };

  return (
    <Card className="shadow-card">
      <CardContent className="p-6">
        <div className="space-y-4">
          <div className="flex items-center space-x-2 mb-3">
            <Sparkles className="h-5 w-5 text-primary" />
            <h2 className="text-lg font-semibold text-foreground">Ask your business question</h2>
          </div>
          
          <Textarea
            placeholder="What are our top performing products this quarter? How has customer satisfaction changed over time? What's the revenue trend by region?"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={handleKeyDown}
            className="min-h-[120px] resize-none border-2 border-border focus:border-primary transition-smooth"
            disabled={isLoading}
          />
          
          {/* Example queries */}
          <div className="space-y-2">
            <p className="text-sm text-muted-foreground">Try these examples:</p>
            <div className="flex flex-wrap gap-2">
              {exampleQueries.map((example, index) => (
                <Button
                  key={index}
                  variant="outline"
                  size="sm"
                  onClick={() => handleExampleClick(example)}
                  disabled={isLoading}
                  className="text-xs"
                >
                  {example}
                </Button>
              ))}
            </div>
          </div>
          
          <div className="flex justify-end">
            <Button 
              onClick={handleSubmit}
              disabled={!query.trim() || isLoading}
              className="bg-gradient-primary hover:opacity-90 transition-smooth shadow-soft"
            >
              {isLoading ? (
                <>
                  <Loader2 className="h-4 w-4 animate-spin mr-2" />
                  Processing...
                </>
              ) : (
                <>
                  <Send className="h-4 w-4 mr-2" />
                  Submit Query
                </>
              )}
            </Button>
          </div>
        </div>
      </CardContent>
    </Card>
  );
};