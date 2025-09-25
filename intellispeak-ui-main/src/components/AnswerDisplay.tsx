import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, LineChart, Line, PieChart, Pie, Cell } from "recharts";
import { CheckCircle, TrendingUp, BarChart3, PieChart as PieChartIcon } from "lucide-react";

interface AnswerDisplayProps {
  answer: string;
  timestamp: string;
  chartData?: any[];
  chartType?: "bar" | "line" | "pie";
  tableData?: any[];
}

// Sample data for demo
const sampleBarData = [
  { name: "Jan", value: 4000, growth: 2400 },
  { name: "Feb", value: 3000, growth: 1398 },
  { name: "Mar", value: 2000, growth: 9800 },
  { name: "Apr", value: 2780, growth: 3908 },
  { name: "May", value: 1890, growth: 4800 },
  { name: "Jun", value: 2390, growth: 3800 },
];

const samplePieData = [
  { name: "Product A", value: 400, fill: "hsl(var(--primary))" },
  { name: "Product B", value: 300, fill: "hsl(var(--accent))" },
  { name: "Product C", value: 200, fill: "hsl(var(--primary-glow))" },
  { name: "Product D", value: 100, fill: "hsl(var(--muted))" },
];

const sampleTableData = [
  { region: "North America", revenue: "$125,000", growth: "+12%", customers: 1250 },
  { region: "Europe", revenue: "$98,500", growth: "+8%", customers: 980 },
  { region: "Asia Pacific", revenue: "$87,200", growth: "+15%", customers: 1100 },
  { region: "Latin America", revenue: "$45,600", growth: "+6%", customers: 520 },
];

export const AnswerDisplay = ({ answer, timestamp, chartType = "bar", chartData, tableData }: AnswerDisplayProps) => {
  const data = chartData || sampleBarData;
  const table = tableData || sampleTableData;

  const renderChart = () => {
    switch (chartType) {
      case "line":
        return (
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={data}>
              <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--muted))" />
              <XAxis dataKey="name" stroke="hsl(var(--muted-foreground))" />
              <YAxis stroke="hsl(var(--muted-foreground))" />
              <Tooltip 
                contentStyle={{ 
                  backgroundColor: "hsl(var(--card))", 
                  border: "1px solid hsl(var(--border))",
                  borderRadius: "8px"
                }} 
              />
              <Line type="monotone" dataKey="value" stroke="hsl(var(--primary))" strokeWidth={3} />
              <Line type="monotone" dataKey="growth" stroke="hsl(var(--accent))" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        );
      
      case "pie":
        return (
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={samplePieData}
                cx="50%"
                cy="50%"
                labelLine={false}
                outerRadius={80}
                dataKey="value"
              >
                {samplePieData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.fill} />
                ))}
              </Pie>
              <Tooltip 
                contentStyle={{ 
                  backgroundColor: "hsl(var(--card))", 
                  border: "1px solid hsl(var(--border))",
                  borderRadius: "8px"
                }} 
              />
            </PieChart>
          </ResponsiveContainer>
        );
      
      default:
        return (
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={data}>
              <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--muted))" />
              <XAxis dataKey="name" stroke="hsl(var(--muted-foreground))" />
              <YAxis stroke="hsl(var(--muted-foreground))" />
              <Tooltip 
                contentStyle={{ 
                  backgroundColor: "hsl(var(--card))", 
                  border: "1px solid hsl(var(--border))",
                  borderRadius: "8px"
                }} 
              />
              <Bar dataKey="value" fill="hsl(var(--primary))" radius={[4, 4, 0, 0]} />
              <Bar dataKey="growth" fill="hsl(var(--accent))" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        );
    }
  };

  const getChartIcon = () => {
    switch (chartType) {
      case "line": return <TrendingUp className="h-5 w-5" />;
      case "pie": return <PieChartIcon className="h-5 w-5" />;
      default: return <BarChart3 className="h-5 w-5" />;
    }
  };

  return (
    <div className="space-y-6">
      {/* Answer Card */}
      <Card className="shadow-card">
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle className="flex items-center space-x-2">
              <CheckCircle className="h-5 w-5 text-primary" />
              <span>AI Analysis</span>
            </CardTitle>
            <Badge variant="secondary" className="text-xs">
              {timestamp}
            </Badge>
          </div>
        </CardHeader>
        <CardContent>
          <p className="text-foreground leading-relaxed text-lg">{answer}</p>
        </CardContent>
      </Card>

      {/* Chart Card */}
      <Card className="shadow-card">
        <CardHeader>
          <CardTitle className="flex items-center space-x-2 text-primary">
            {getChartIcon()}
            <span>Data Visualization</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          {renderChart()}
        </CardContent>
      </Card>

      {/* Table Card */}
      <Card className="shadow-card">
        <CardHeader>
          <CardTitle className="text-primary">Detailed Breakdown</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-border">
                  <th className="text-left p-3 font-semibold text-foreground">Region</th>
                  <th className="text-right p-3 font-semibold text-foreground">Revenue</th>
                  <th className="text-right p-3 font-semibold text-foreground">Growth</th>
                  <th className="text-right p-3 font-semibold text-foreground">Customers</th>
                </tr>
              </thead>
              <tbody>
                {table.map((row, index) => (
                  <tr key={index} className="border-b border-border hover:bg-muted/50 transition-smooth">
                    <td className="p-3 font-medium text-foreground">{row.region}</td>
                    <td className="p-3 text-right text-foreground">{row.revenue}</td>
                    <td className="p-3 text-right">
                      <span className={`font-medium ${
                        row.growth.startsWith('+') ? 'text-primary' : 'text-destructive'
                      }`}>
                        {row.growth}
                      </span>
                    </td>
                    <td className="p-3 text-right text-foreground">{row.customers.toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};