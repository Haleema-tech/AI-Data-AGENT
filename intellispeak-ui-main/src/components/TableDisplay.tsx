import { useState, useMemo } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { 
  Table, 
  TableBody, 
  TableCell, 
  TableHead, 
  TableHeader, 
  TableRow 
} from "@/components/ui/table";
import { 
  Table as TableIcon, 
  Search, 
  ArrowUpDown, 
  ArrowUp, 
  ArrowDown,
  Download,
  Eye,
  EyeOff
} from "lucide-react";

interface TableData {
  name: string;
  columns: string[];
  rows: any[][];
}

interface TableDisplayProps {
  table: TableData;
  title?: string;
}

type SortDirection = 'asc' | 'desc' | null;
type SortConfig = {
  column: string;
  direction: SortDirection;
};

export const TableDisplay = ({ table, title }: TableDisplayProps) => {
  const [searchTerm, setSearchTerm] = useState("");
  const [sortConfig, setSortConfig] = useState<SortConfig>({ column: '', direction: null });
  const [showAllColumns, setShowAllColumns] = useState(false);
  const [visibleColumns, setVisibleColumns] = useState<string[]>([]);

  // Initialize visible columns (show first 5 by default)
  useMemo(() => {
    if (visibleColumns.length === 0) {
      setVisibleColumns(table.columns.slice(0, 5));
    }
  }, [table.columns, visibleColumns.length]);

  const filteredAndSortedData = useMemo(() => {
    let filtered = table.rows;

    // Apply search filter
    if (searchTerm) {
      filtered = table.rows.filter(row =>
        row.some(cell =>
          String(cell).toLowerCase().includes(searchTerm.toLowerCase())
        )
      );
    }

    // Apply sorting
    if (sortConfig.column && sortConfig.direction) {
      const columnIndex = table.columns.indexOf(sortConfig.column);
      if (columnIndex !== -1) {
        filtered = [...filtered].sort((a, b) => {
          const aVal = a[columnIndex];
          const bVal = b[columnIndex];
          
          // Handle null/undefined values
          if (aVal == null && bVal == null) return 0;
          if (aVal == null) return 1;
          if (bVal == null) return -1;

          // Try to compare as numbers first
          const aNum = Number(aVal);
          const bNum = Number(bVal);
          if (!isNaN(aNum) && !isNaN(bNum)) {
            return sortConfig.direction === 'asc' ? aNum - bNum : bNum - aNum;
          }

          // Fall back to string comparison
          const aStr = String(aVal).toLowerCase();
          const bStr = String(bVal).toLowerCase();
          if (sortConfig.direction === 'asc') {
            return aStr.localeCompare(bStr);
          } else {
            return bStr.localeCompare(aStr);
          }
        });
      }
    }

    return filtered;
  }, [table.rows, searchTerm, sortConfig, table.columns]);

  const handleSort = (column: string) => {
    setSortConfig(prev => ({
      column,
      direction: prev.column === column 
        ? prev.direction === 'asc' ? 'desc' : prev.direction === 'desc' ? null : 'asc'
        : 'asc'
    }));
  };

  const toggleColumnVisibility = (column: string) => {
    if (visibleColumns.includes(column)) {
      setVisibleColumns(prev => prev.filter(col => col !== column));
    } else {
      setVisibleColumns(prev => [...prev, column]);
    }
  };

  const exportToCSV = () => {
    const csvContent = [
      table.columns.join(','),
      ...table.rows.map(row => 
        row.map(cell => `"${String(cell).replace(/"/g, '""')}"`).join(',')
      )
    ].join('\n');

    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `${table.name || 'table'}.csv`;
    link.click();
    URL.revokeObjectURL(url);
  };

  const formatCellValue = (value: any) => {
    if (value === null || value === undefined) {
      return <span className="text-muted-foreground italic">null</span>;
    }
    
    if (typeof value === 'number') {
      return value.toLocaleString();
    }
    
    if (typeof value === 'string' && value.length > 50) {
      return (
        <span title={value}>
          {value.substring(0, 50)}...
        </span>
      );
    }
    
    return String(value);
  };

  const getSortIcon = (column: string) => {
    if (sortConfig.column !== column) {
      return <ArrowUpDown className="h-4 w-4 text-muted-foreground" />;
    }
    if (sortConfig.direction === 'asc') {
      return <ArrowUp className="h-4 w-4 text-primary" />;
    }
    if (sortConfig.direction === 'desc') {
      return <ArrowDown className="h-4 w-4 text-primary" />;
    }
    return <ArrowUpDown className="h-4 w-4 text-muted-foreground" />;
  };

  return (
    <Card className="shadow-card">
      <CardHeader className="pb-3">
        <div className="flex items-center justify-between">
          <CardTitle className="flex items-center gap-2">
            <TableIcon className="h-5 w-5 text-primary" />
            {title || table.name}
          </CardTitle>
          <div className="flex items-center gap-2">
            <Badge variant="secondary">
              {filteredAndSortedData.length} rows
            </Badge>
            <Button
              size="sm"
              variant="outline"
              onClick={exportToCSV}
              className="h-8"
            >
              <Download className="h-4 w-4 mr-1" />
              Export
            </Button>
          </div>
        </div>
      </CardHeader>
      
      <CardContent className="space-y-4">
        {/* Search and Controls */}
        <div className="flex flex-col sm:flex-row gap-4">
          <div className="relative flex-1">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
            <Input
              placeholder="Search table data..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="pl-10"
            />
          </div>
          
          <div className="flex items-center gap-2">
            <Button
              size="sm"
              variant="outline"
              onClick={() => setShowAllColumns(!showAllColumns)}
              className="h-8"
            >
              {showAllColumns ? (
                <>
                  <EyeOff className="h-4 w-4 mr-1" />
                  Hide Columns
                </>
              ) : (
                <>
                  <Eye className="h-4 w-4 mr-1" />
                  Show All
                </>
              )}
            </Button>
          </div>
        </div>

        {/* Column Visibility Controls */}
        {showAllColumns && (
          <div className="space-y-2">
            <p className="text-sm font-medium text-muted-foreground">Column Visibility:</p>
            <div className="flex flex-wrap gap-2">
              {table.columns.map((column) => (
                <Button
                  key={column}
                  size="sm"
                  variant={visibleColumns.includes(column) ? "default" : "outline"}
                  onClick={() => toggleColumnVisibility(column)}
                  className="h-8"
                >
                  {column}
                </Button>
              ))}
            </div>
          </div>
        )}

        {/* Table */}
        <div className="border rounded-lg overflow-hidden">
          <div className="overflow-x-auto">
            <Table>
              <TableHeader>
                <TableRow>
                  {table.columns
                    .filter(column => visibleColumns.includes(column))
                    .map((column) => (
                      <TableHead 
                        key={column}
                        className="cursor-pointer hover:bg-muted/50 select-none"
                        onClick={() => handleSort(column)}
                      >
                        <div className="flex items-center gap-2">
                          {column}
                          {getSortIcon(column)}
                        </div>
                      </TableHead>
                    ))}
                </TableRow>
              </TableHeader>
              <TableBody>
                {filteredAndSortedData.length === 0 ? (
                  <TableRow>
                    <TableCell 
                      colSpan={visibleColumns.length} 
                      className="text-center py-8 text-muted-foreground"
                    >
                      {searchTerm ? 'No data matches your search' : 'No data available'}
                    </TableCell>
                  </TableRow>
                ) : (
                  filteredAndSortedData.map((row, rowIndex) => (
                    <TableRow key={rowIndex}>
                      {table.columns
                        .filter(column => visibleColumns.includes(column))
                        .map((column, colIndex) => {
                          const originalColIndex = table.columns.indexOf(column);
                          return (
                            <TableCell key={colIndex} className="max-w-xs">
                              {formatCellValue(row[originalColIndex])}
                            </TableCell>
                          );
                        })}
                    </TableRow>
                  ))
                )}
              </TableBody>
            </Table>
          </div>
        </div>

        {/* Table Info */}
        <div className="text-sm text-muted-foreground">
          Showing {filteredAndSortedData.length} of {table.rows.length} rows
          {searchTerm && ` (filtered by "${searchTerm}")`}
        </div>
      </CardContent>
    </Card>
  );
};
