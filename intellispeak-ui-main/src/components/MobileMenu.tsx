import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Sheet, SheetContent, SheetTrigger } from "@/components/ui/sheet";
import { HistorySidebar } from "./HistorySidebar";
import { Menu, X } from "lucide-react";

interface MobileMenuProps {
  history: any[];
  onSelectItem: (item: any) => void;
  selectedId?: string;
  onClearHistory?: () => void;
}

export const MobileMenu = ({ 
  history, 
  onSelectItem, 
  selectedId, 
  onClearHistory 
}: MobileMenuProps) => {
  const [isOpen, setIsOpen] = useState(false);

  return (
    <Sheet open={isOpen} onOpenChange={setIsOpen}>
      <SheetTrigger asChild>
        <Button
          variant="outline"
          size="sm"
          className="lg:hidden"
        >
          <Menu className="h-4 w-4 mr-2" />
          History
        </Button>
      </SheetTrigger>
      <SheetContent side="left" className="w-80 p-0">
        <div className="h-full">
          <HistorySidebar
            history={history}
            onSelectItem={(item) => {
              onSelectItem(item);
              setIsOpen(false);
            }}
            selectedId={selectedId}
            onClearHistory={onClearHistory}
          />
        </div>
      </SheetContent>
    </Sheet>
  );
};
