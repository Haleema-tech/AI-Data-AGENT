import { useMemo } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { 
  BarChart, 
  Bar, 
  LineChart, 
  Line, 
  PieChart, 
  Pie, 
  Cell, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  Legend, 
  ResponsiveContainer 
} from "recharts";
import { 
  BarChart3, 
  TrendingUp, 
  PieChart as PieChartIcon, 
  BarChart2 
} from "lucide-react";

interface ChartDisplayProps {
  type: "line" | "bar" | "pie" | "histogram";
  data: any;
  title?: string;
}

const COLORS = [
  '#8884d8', '#82ca9d', '#ffc658', '#ff7300', '#00ff00', 
  '#ff00ff', '#00ffff', '#ff0000', '#0000ff', '#ffff00'
];

export const ChartDisplay = ({ type, data, title }: ChartDisplayProps) => {
  const chartData = useMemo(() => {
    if (!data) return [];

    switch (type) {
      case 'line':
      case 'bar':
        if (data.labels && data.series) {
          return data.labels.map((label: string, index: number) => {
            const dataPoint: any = { name: label };
            data.series.forEach((series: any) => {
              dataPoint[series.name] = series.data[index];
            });
            return dataPoint;
          });
        }
        return [];

      case 'pie':
        if (data.labels && data.series) {
          return data.labels.map((label: string, index: number) => ({
            name: label,
            value: data.series[index]
          }));
        }
        return [];

      case 'histogram':
        if (data.bins && data.counts) {
          return data.bins.map((bin: string, index: number) => ({
            name: bin,
            value: data.counts[index]
          }));
        }
        return [];

      default:
        return [];
    }
  }, [type, data]);

  const renderChart = () => {
    if (chartData.length === 0) {
      return (
        <div className="flex items-center justify-center h-64 text-muted-foreground">
          No data available for chart
        </div>
      );
    }

    switch (type) {
      case 'line':
        return (
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip />
              <Legend />
              {data.series?.map((series: any, index: number) => (
                <Line
                  key={series.name}
                  type="monotone"
                  dataKey={series.name}
                  stroke={COLORS[index % COLORS.length]}
                  strokeWidth={2}
                  dot={{ r: 4 }}
                />
              ))}
            </LineChart>
          </ResponsiveContainer>
        );

      case 'bar':
        return (
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip />
              <Legend />
              {data.series?.map((series: any, index: number) => (
                <Bar
                  key={series.name}
                  dataKey={series.name}
                  fill={COLORS[index % COLORS.length]}
                />
              ))}
            </BarChart>
          </ResponsiveContainer>
        );

      case 'pie':
        return (
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={chartData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                outerRadius={80}
                fill="#8884d8"
                dataKey="value"
              >
                {chartData.map((entry: any, index: number) => (
                  <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        );

      case 'histogram':
        return (
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="value" fill="#8884d8" />
            </BarChart>
          </ResponsiveContainer>
        );

      default:
        return (
          <div className="flex items-center justify-center h-64 text-muted-foreground">
            Unsupported chart type: {type}
          </div>
        );
    }
  };

  const getChartIcon = () => {
    switch (type) {
      case 'line':
        return <TrendingUp className="h-5 w-5 text-primary" />;
      case 'bar':
        return <BarChart3 className="h-5 w-5 text-primary" />;
      case 'pie':
        return <PieChartIcon className="h-5 w-5 text-primary" />;
      case 'histogram':
        return <BarChart2 className="h-5 w-5 text-primary" />;
      default:
        return <BarChart3 className="h-5 w-5 text-primary" />;
    }
  };

  const getChartTypeLabel = () => {
    switch (type) {
      case 'line':
        return 'Line Chart';
      case 'bar':
        return 'Bar Chart';
      case 'pie':
        return 'Pie Chart';
      case 'histogram':
        return 'Histogram';
      default:
        return 'Chart';
    }
  };

  return (
    <Card className="shadow-card">
      <CardHeader className="pb-3">
        <div className="flex items-center justify-between">
          <CardTitle className="flex items-center gap-2">
            {getChartIcon()}
            {title || getChartTypeLabel()}
          </CardTitle>
          <Badge variant="secondary" className="text-xs">
            {chartData.length} data points
          </Badge>
        </div>
      </CardHeader>
      
      <CardContent>
        <div className="w-full">
          {renderChart()}
        </div>
        
        {/* Chart Info */}
        {chartData.length > 0 && (
          <div className="mt-4 text-sm text-muted-foreground">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
              <div>
                <span className="font-medium">Type:</span> {getChartTypeLabel()}
              </div>
              <div>
                <span className="font-medium">Data Points:</span> {chartData.length}
              </div>
              {data.series && (
                <div>
                  <span className="font-medium">Series:</span> {data.series.length}
                </div>
              )}
              {data.labels && (
                <div>
                  <span className="font-medium">Categories:</span> {data.labels.length}
                </div>
              )}
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  );
};
