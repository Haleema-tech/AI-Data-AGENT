import { useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Button } from "@/components/ui/button";
import { AlertDialog, AlertDialogAction, AlertDialogCancel, AlertDialogContent, AlertDialogDescription, AlertDialogFooter, AlertDialogHeader, AlertDialogTitle, AlertDialogTrigger } from "@/components/ui/alert-dialog";
import { Clock, MessageSquare, TrendingUp, Trash2, ChevronDown, ChevronUp, History } from "lucide-react";

interface HistoryItem {
  id: string;
  query: string;
  timestamp: string;
  response: any;
}

interface HistorySidebarProps {
  history: HistoryItem[];
  onSelectItem: (item: HistoryItem) => void;
  selectedId?: string;
  onClearHistory?: () => void;
}

export const HistorySidebar = ({ 
  history, 
  onSelectItem, 
  selectedId,
  onClearHistory
}: HistorySidebarProps) => {
  const [isExpanded, setIsExpanded] = useState(true);

  const formatTime = (timestamp: string) => {
    const date = new Date(timestamp);
    const now = new Date();
    const diffInMinutes = Math.floor((now.getTime() - date.getTime()) / (1000 * 60));
    
    if (diffInMinutes < 1) return "Just now";
    if (diffInMinutes < 60) return `${diffInMinutes}m ago`;
    if (diffInMinutes < 1440) return `${Math.floor(diffInMinutes / 60)}h ago`;
    return date.toLocaleDateString();
  };

  const getQueryType = (query: string) => {
    const lowerQuery = query.toLowerCase();
    if (lowerQuery.includes('revenue') || lowerQuery.includes('sales')) return 'revenue';
    if (lowerQuery.includes('monthly') || lowerQuery.includes('month')) return 'trend';
    if (lowerQuery.includes('customer') || lowerQuery.includes('spend')) return 'customer';
    return 'analysis';
  };

  const getTypeColor = (type: string) => {
    switch (type) {
      case "revenue":
        return "bg-green-100 text-green-800";
      case "trend":
        return "bg-blue-100 text-blue-800";
      case "customer":
        return "bg-purple-100 text-purple-800";
      case "analysis":
        return "bg-gray-100 text-gray-800";
      default:
        return "bg-gray-100 text-gray-800";
    }
  };

  return (
    <Card className="h-fit shadow-card">
      <CardHeader className="pb-3">
        <div className="flex items-center justify-between">
          <CardTitle className="flex items-center gap-2">
            <History className="h-5 w-5 text-primary" />
            Query History
            {history.length > 0 && (
              <Badge variant="secondary" className="ml-2">
                {history.length}
              </Badge>
            )}
          </CardTitle>
          <div className="flex items-center gap-1">
            {history.length > 0 && onClearHistory && (
              <AlertDialog>
                <AlertDialogTrigger asChild>
                  <Button
                    variant="ghost"
                    size="sm"
                    className="h-8 w-8 p-0 text-muted-foreground hover:text-destructive"
                  >
                    <Trash2 className="h-4 w-4" />
                  </Button>
                </AlertDialogTrigger>
                <AlertDialogContent>
                  <AlertDialogHeader>
                    <AlertDialogTitle>Clear History</AlertDialogTitle>
                    <AlertDialogDescription>
                      Are you sure you want to clear all query history? This action cannot be undone.
                    </AlertDialogDescription>
                  </AlertDialogHeader>
                  <AlertDialogFooter>
                    <AlertDialogCancel>Cancel</AlertDialogCancel>
                    <AlertDialogAction onClick={onClearHistory} className="bg-destructive text-destructive-foreground hover:bg-destructive/90">
                      Clear History
                    </AlertDialogAction>
                  </AlertDialogFooter>
                </AlertDialogContent>
              </AlertDialog>
            )}
            <Button
              variant="ghost"
              size="sm"
              onClick={() => setIsExpanded(!isExpanded)}
              className="h-8 w-8 p-0"
            >
              {isExpanded ? (
                <ChevronUp className="h-4 w-4" />
              ) : (
                <ChevronDown className="h-4 w-4" />
              )}
            </Button>
          </div>
        </div>
      </CardHeader>
      
      {isExpanded && (
        <CardContent className="pt-0">
          <ScrollArea className="h-96">
            {history.length === 0 ? (
              <div className="text-center py-8 text-muted-foreground">
                <History className="h-12 w-12 mx-auto mb-3 opacity-50" />
                <p className="text-sm">No queries yet</p>
                <p className="text-xs">Your query history will appear here</p>
              </div>
            ) : (
              <div className="space-y-2">
                {history.map((item) => {
                  const queryType = getQueryType(item.query);
                  return (
                    <div
                      key={item.id}
                      onClick={() => onSelectItem(item)}
                      className={`p-3 rounded-lg border cursor-pointer transition-all hover:bg-muted/50 ${
                        selectedId === item.id 
                          ? "bg-primary/10 border-primary/20" 
                          : "border-border"
                      }`}
                    >
                      <div className="space-y-2">
                        <div className="flex items-start justify-between gap-2">
                          <p className="text-sm font-medium line-clamp-2">
                            {item.query}
                          </p>
                          <Badge 
                            variant="secondary" 
                            className={`text-xs shrink-0 ${getTypeColor(queryType)}`}
                          >
                            {queryType}
                          </Badge>
                        </div>
                        
                        <div className="flex items-center gap-1 text-xs text-muted-foreground">
                          <Clock className="h-3 w-3" />
                          {formatTime(item.timestamp)}
                        </div>

                        {/* Show response summary if available */}
                        {item.response && (
                          <div className="text-xs text-muted-foreground">
                            {item.response.tables?.length > 0 && (
                              <span>{item.response.tables.length} table{item.response.tables.length !== 1 ? 's' : ''}</span>
                            )}
                            {item.response.charts?.length > 0 && (
                              <span className="ml-2">{item.response.charts.length} chart{item.response.charts.length !== 1 ? 's' : ''}</span>
                            )}
                          </div>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </ScrollArea>
        </CardContent>
      )}
    </Card>
  );
};