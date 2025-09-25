# AI Data Agent - React Frontend

A polished, production-ready React frontend for the AI Data Agent that connects to the FastAPI backend and displays dynamic charts, tables, and AI-generated insights.

## 🚀 Features

### **Core Functionality**
- **Natural Language Queries**: Ask questions in plain English
- **AI-Powered Responses**: Get intelligent answers with explanations
- **Dynamic Charts**: Interactive visualizations using Recharts
- **Data Tables**: Sortable, searchable, exportable tables
- **Query History**: Track and revisit past queries
- **Real-time Processing**: Async API integration with loading states

### **UI/UX Features**
- **Responsive Design**: Works on desktop, tablet, and mobile
- **Modern UI**: Clean, professional dashboard design
- **Loading States**: Smooth loading indicators and transitions
- **Error Handling**: User-friendly error messages and fallbacks
- **Demo Mode**: Works standalone with mock data for testing

## 🛠️ Tech Stack

- **React 18** with TypeScript
- **Vite** for fast development and building
- **Tailwind CSS** for styling
- **Recharts** for data visualization
- **Radix UI** for accessible components
- **Lucide React** for icons
- **React Query** for state management

## 📦 Installation

```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the root directory:

```env
# API Configuration
VITE_API_BASE_URL=http://localhost:8000
VITE_USE_DEMO=true
```

### Backend Integration

The frontend automatically detects if the backend is available:
- If `VITE_USE_DEMO=true` or backend is unreachable, uses mock data
- If backend is available, makes real API calls to `/api/query`

## 🎨 Components

### **QueryInput**
- Natural language input with examples
- Loading states and validation
- Keyboard shortcuts (Enter to submit)

### **AnswerCard**
- Displays AI-generated answers
- Shows warnings and data quality issues
- Collapsible SQL explanation and generated code
- Copy-to-clipboard functionality

### **TableDisplay**
- Responsive data tables
- Search and filtering
- Column sorting
- CSV export
- Column visibility controls
- Mobile-optimized scrolling

### **ChartDisplay**
- Line charts for time series data
- Bar charts for categorical data
- Pie charts for distributions
- Histograms for numeric distributions
- Responsive and interactive

### **HistorySidebar**
- Query history tracking
- Click to reload previous queries
- Clear history functionality
- Mobile-friendly drawer

## 📱 Responsive Design

### **Desktop (lg+)**
- Sidebar with query history
- Two-column chart layout
- Full table functionality

### **Tablet (md-lg)**
- Collapsible sidebar
- Single-column chart layout
- Optimized table scrolling

### **Mobile (sm)**
- Drawer-based history menu
- Stacked layout
- Touch-friendly interactions
- Horizontal table scrolling

## 🔌 API Integration

### **Query Submission**
```typescript
const response = await useQueryAPI.submitQuery("Show me revenue by category");
```

### **Response Format**
```typescript
interface QueryResponse {
  answer: string;                    // Human-readable summary
  tables: Array<{                   // Data tables
    name: string;
    columns: string[];
    rows: any[][];
  }>;
  charts: Array<{                   // Chart configurations
    type: "line" | "bar" | "pie" | "histogram";
    data: any;
  }>;
  generated_sql: string;            // SQL query used
  explanation: string;              // SQL explanation
  warnings: string[];               // Data quality warnings
}
```

## 🎯 Demo Mode

The frontend includes comprehensive demo data for testing:

### **Sample Queries**
- "Show me revenue by category" → Revenue analysis with bar chart
- "What are the monthly sales trends?" → Time series with line chart
- "Which customers spent the most?" → Customer analysis with pie chart

### **Mock Data**
- Realistic business data
- Multiple chart types
- Various table structures
- Warning scenarios

## 🚀 Getting Started

1. **Clone and Install**
   ```bash
   git clone <repository>
   cd intellispeak-ui-main
   npm install
   ```

2. **Start Development**
   ```bash
   npm run dev
   ```

3. **Open Browser**
   Navigate to `http://localhost:5173`

4. **Try Demo Queries**
   - Click example buttons or type your own questions
   - Explore the generated charts and tables
   - Check the query history sidebar

## 🔧 Development

### **Project Structure**
```
src/
├── components/           # React components
│   ├── ui/              # Reusable UI components
│   ├── AnswerCard.tsx   # AI response display
│   ├── ChartDisplay.tsx # Chart rendering
│   ├── TableDisplay.tsx # Data table
│   └── ...
├── hooks/               # Custom React hooks
│   └── useQueryAPI.ts   # API integration
├── pages/               # Page components
│   └── Index.tsx        # Main dashboard
└── services/            # API services
```

### **Adding New Chart Types**
1. Update the `ChartType` interface
2. Add rendering logic in `ChartDisplay.tsx`
3. Update the chart suggestion logic

### **Customizing Styling**
- Modify Tailwind classes in components
- Update color scheme in `tailwind.config.ts`
- Add custom CSS in `index.css`

## 🧪 Testing

### **Manual Testing**
1. Test all example queries
2. Verify responsive design on different screen sizes
3. Check error handling with invalid queries
4. Test history functionality

### **Demo Scenarios**
- Revenue analysis with bar charts
- Time series with line charts
- Customer segmentation with pie charts
- Data quality warnings

## 🚀 Production Deployment

### **Build for Production**
```bash
npm run build
```

### **Environment Configuration**
```env
VITE_API_BASE_URL=https://your-api-domain.com
VITE_USE_DEMO=false
```

### **Deployment Options**
- **Vercel**: `vercel --prod`
- **Netlify**: Connect GitHub repository
- **Docker**: Use provided Dockerfile
- **Static Hosting**: Upload `dist/` folder

## 🔗 Backend Integration

The frontend is designed to work with the FastAPI backend:

1. **Start Backend**: Run the Python FastAPI server
2. **Update Config**: Set `VITE_API_BASE_URL` to backend URL
3. **Disable Demo**: Set `VITE_USE_DEMO=false`
4. **Test Integration**: Submit real queries

## 📊 Performance

### **Optimizations**
- Lazy loading for large datasets
- Virtual scrolling for tables
- Memoized chart components
- Efficient re-rendering

### **Bundle Size**
- Tree-shaking enabled
- Code splitting by route
- Optimized dependencies

## 🐛 Troubleshooting

### **Common Issues**
1. **Charts not rendering**: Check Recharts installation
2. **API errors**: Verify backend URL and CORS settings
3. **Mobile layout**: Test responsive breakpoints
4. **Build errors**: Check TypeScript types and imports

### **Debug Mode**
```bash
# Enable debug logging
VITE_DEBUG=true npm run dev
```

## 📝 License

This project is part of the AI Data Agent system. See the main repository for license information.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

---

**Ready to analyze your data with AI-powered insights!** 🚀
