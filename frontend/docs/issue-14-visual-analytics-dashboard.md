# Issue #14: Visual Analytics Dashboard

## Description

Create a visual analytics dashboard with charts and graphs displaying usage statistics, quota information, and trends. Provide users with insights into their tutorial generation activity and resource consumption.

## Implementation Checklist

- [x] Create overview statistics component
- [x] Install and setup Recharts library
- [x] Build usage charts (Area chart for trends)
- [x] Build activity distribution chart (Pie chart)
- [x] Create quota visualization component (Progress bars)
- [x] Display monthly usage statistics
- [x] Implement data export features (CSV/JSON)
- [x] Add loading states for data fetching (Skeleton components)
- [x] Ensure charts are responsive
- [x] Add tooltips and legends for clarity

## Technical Details

- **Visualization**: `recharts` for SVG-based responsive charts.
- **Data Handling**: Concurrent fetching of user stats and analytics data.
- **Performance**: Lazy loading of chart components and memoization of data props.
- **Export**: Client-side Blob generation for CSV/JSON formats.

## Key Components

- `QuotaOverview.tsx`: Progress tracking for tutorials and tokens.
- `UsageCharts.tsx`: Trend and distribution visualizations.
