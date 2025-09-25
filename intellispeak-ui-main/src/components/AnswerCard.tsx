import { useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from "@/components/ui/collapsible";
import { 
  MessageSquare, 
  ChevronDown, 
  ChevronUp, 
  Code, 
  AlertTriangle, 
  Info,
  Copy,
  Check
} from "lucide-react";
import { useToast } from "@/hooks/use-toast";

interface AnswerCardProps {
  answer: string;
  warnings?: string[];
  explanation?: string;
  generatedSQL?: string;
}

export const AnswerCard = ({ 
  answer, 
  warnings = [], 
  explanation, 
  generatedSQL 
}: AnswerCardProps) => {
  const [showExplanation, setShowExplanation] = useState(false);
  const [showSQL, setShowSQL] = useState(false);
  const [copied, setCopied] = useState(false);
  const { toast } = useToast();

  const handleCopySQL = async () => {
    if (generatedSQL) {
      try {
        await navigator.clipboard.writeText(generatedSQL);
        setCopied(true);
        toast({
          title: "SQL copied to clipboard",
          description: "The generated SQL query has been copied to your clipboard.",
        });
        setTimeout(() => setCopied(false), 2000);
      } catch (error) {
        toast({
          title: "Failed to copy SQL",
          description: "Unable to copy SQL to clipboard. Please try again.",
          variant: "destructive",
        });
      }
    }
  };

  return (
    <div className="space-y-4">
      {/* Main Answer Card */}
      <Card className="shadow-card">
        <CardHeader className="pb-3">
          <CardTitle className="flex items-center gap-2">
            <MessageSquare className="h-5 w-5 text-primary" />
            AI Analysis
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="prose prose-sm max-w-none">
            <p className="text-foreground leading-relaxed whitespace-pre-wrap">
              {answer}
            </p>
          </div>

          {/* Warnings */}
          {warnings.length > 0 && (
            <Alert className="border-amber-200 bg-amber-50">
              <AlertTriangle className="h-4 w-4 text-amber-600" />
              <AlertDescription className="text-amber-800">
                <div className="space-y-1">
                  <p className="font-medium">Data Quality Warnings:</p>
                  <ul className="list-disc list-inside space-y-1">
                    {warnings.map((warning, index) => (
                      <li key={index} className="text-sm">{warning}</li>
                    ))}
                  </ul>
                </div>
              </AlertDescription>
            </Alert>
          )}

          {/* Additional Information */}
          {(explanation || generatedSQL) && (
            <div className="space-y-3">
              {/* Explanation */}
              {explanation && (
                <Collapsible open={showExplanation} onOpenChange={setShowExplanation}>
                  <CollapsibleTrigger asChild>
                    <Button variant="outline" className="w-full justify-between">
                      <div className="flex items-center gap-2">
                        <Info className="h-4 w-4" />
                        <span>View Explanation</span>
                      </div>
                      {showExplanation ? (
                        <ChevronUp className="h-4 w-4" />
                      ) : (
                        <ChevronDown className="h-4 w-4" />
                      )}
                    </Button>
                  </CollapsibleTrigger>
                  <CollapsibleContent className="mt-3">
                    <Card className="bg-muted/50">
                      <CardContent className="pt-4">
                        <p className="text-sm text-muted-foreground leading-relaxed">
                          {explanation}
                        </p>
                      </CardContent>
                    </Card>
                  </CollapsibleContent>
                </Collapsible>
              )}

              {/* Generated SQL */}
              {generatedSQL && (
                <Collapsible open={showSQL} onOpenChange={setShowSQL}>
                  <CollapsibleTrigger asChild>
                    <Button variant="outline" className="w-full justify-between">
                      <div className="flex items-center gap-2">
                        <Code className="h-4 w-4" />
                        <span>View Generated SQL</span>
                      </div>
                      {showSQL ? (
                        <ChevronUp className="h-4 w-4" />
                      ) : (
                        <ChevronDown className="h-4 w-4" />
                      )}
                    </Button>
                  </CollapsibleTrigger>
                  <CollapsibleContent className="mt-3">
                    <Card className="bg-muted/50">
                      <CardContent className="pt-4">
                        <div className="flex items-center justify-between mb-3">
                          <Badge variant="secondary" className="text-xs">
                            Generated SQL Query
                          </Badge>
                          <Button
                            size="sm"
                            variant="ghost"
                            onClick={handleCopySQL}
                            className="h-8 px-2"
                          >
                            {copied ? (
                              <Check className="h-4 w-4 text-green-600" />
                            ) : (
                              <Copy className="h-4 w-4" />
                            )}
                          </Button>
                        </div>
                        <pre className="text-xs bg-background p-3 rounded border overflow-x-auto">
                          <code className="text-foreground">{generatedSQL}</code>
                        </pre>
                      </CardContent>
                    </Card>
                  </CollapsibleContent>
                </Collapsible>
              )}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
};
