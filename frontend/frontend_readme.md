# 🌐 Vid2Doc Frontend (React)

The Vid2Doc frontend is a modern, responsive web application built with React and Vite. It provides a sleek interface for converting YouTube videos into structured tutorials, managing user conversion history, and tracking processing progress in real-time.

## ✨ Highlights

- **Modern UI Redesign**: A diverse design system featuring "Sky & Glass" authentication, "Clean Purple" settings, and "Dark/Neon" landing pages.
- **Mock Mode**: Built-in mock data mode for frontend-only development without a backend.
- **Advanced Analytics**: Visual dashboard with credit-based quota tracking, usage trends, and activity distribution powered by Recharts.
- **Credit System**: Clear resource tracking with 40 credits per video conversion (Free: 200 credits, Pro: 4,000 credits).
- **Plan Upgrades**: Seamless in-app tier upgrade flow from Free to Pro plan.
- **History Management**: Dedicated history page with search, filtering, and pagination for viewing all conversions.
- **Real-time Processing**: Track video conversion milestones (transcribing, frame selection, guide generation) with interactive progress indicators.
- **Smart Notifications**: Comprehensive toast notification system for success, warning (low credits), and error feedback.
- **Interactive Tutorials**: View generated guides with step-by-step navigation, clickable timestamps, and embedded video frames.
- **Secure Authentication**: Email verification and password recovery flows.
- **User Dashboard**: Manage your tutorial library and track usage statistics.

## 🛠️ Tech Stack

- **Framework**: React 18 + Vite
- **Styling**: Tailwind CSS (with custom theme variables)
- **Visualization**: Recharts
- **Notifications**: React Toastify
- **Icons**: Lucide React
- **Animations**: CSS Transitions & Custom Keyframes
- **State Management**: Context API + Custom Hooks
- **Routing**: React Router DOM v6 (with route-based code splitting)

## 🚀 Getting Started

1. **Install Dependencies**

   ```bash
   npm install
   ```

2. **Environment Configuration**
   Create a `.env` file in this directory (for local development only):

   > **Note**: For Docker, these are configured automatically in `docker-compose.yml`.

   ```env
   VITE_API_URL=http://localhost:8000
   # Enable Mock Mode for frontend-only dev
   VITE_USE_MOCK=true
   ```

3. **Development Mode**

   ```bash
   npm run dev
   ```

4. **Build for Production**

   ```bash
   npm run build
   ```

## 📂 Folder Structure

- `src/components`: Reusable UI elements (Buttons, Inputs, Cards, etc.)
- `src/pages`: Main view components (Dashboard, CreateTutorial, History, Login, Pricing, Settings, etc.)
- `src/context`: Authentication and Theme state management.
- `src/hooks`: Custom hooks for API interaction and utilities.
- `src/docs`: Detailed implementation documentation:
  - [Issue #18: Final UI Polish](docs/issue-18-final-ui-polish.md)
  - [Issue #19: Cross-Browser Testing](docs/issue-19-cross-browser-testing.md)
  - [Issue #20: Final QA & UAT](docs/issue-20-final-qa-uat.md)
  - [Issue #21: Documentation & User Guides](docs/issue-21-documentation-user-guides.md)
  - [Issue #23: Theme Fixes & UI Polish](docs/issue-23-theme-fixes.md)

- `src/guide`: User Manuals and Admin Guides:
  - [User Manual](guide/USER_MANUAL.md)
  - [Admin Guide](guide/ADMIN_GUIDE.md)
  - [FAQ & Troubleshooting](guide/FAQ_AND_TROUBLESHOOTING.md)

## 🎨 Theme Configuration

The application uses a centralized CSS variable system in `src/index.css`:

- `--bg-primary`: Deep Slate
- `--bg-secondary`: Navy Slate
- `--accent-primary`: Emerald Green
- `--text-primary`: Ghost White

## 🧪 Testing & Reliability

The frontend maintains a high standard of reliability through a dual-layer testing approach:

- **Unit Testing**: Powered by Vitest, focusing on component logic and states.
- **End-to-End Testing**: Powered by Playwright, verifying user flows across multiple browsers.

### Latest Test Results

- ✅ **Unit Tests**: 18/18 passing
- ✅ **E2E Tests**: 12/12 passing (Chromium, Firefox, Webkit)

See [test-results.md](test-results.md) for full details.
