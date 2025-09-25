import { BrainCircuit } from "lucide-react";

export const Header = () => {
  return (
    <header className="bg-card shadow-card border-b border-border">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          <div className="flex items-center space-x-3">
            <div className="p-2 bg-gradient-primary rounded-lg">
              <BrainCircuit className="h-6 w-6 text-primary-foreground" />
            </div>
            <h1 className="text-2xl font-bold bg-gradient-primary bg-clip-text text-transparent">
              AI Data Agent
            </h1>
          </div>
          
          <div className="flex items-center space-x-4">
            <div className="w-8 h-8 bg-gradient-accent rounded-full flex items-center justify-center">
              <span className="text-sm font-medium text-accent-foreground">AI</span>
            </div>
          </div>
        </div>
      </div>
    </header>
  );
};