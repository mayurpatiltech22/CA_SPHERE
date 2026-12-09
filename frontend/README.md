# CA SPHERE Frontend

React + TypeScript + Vite frontend for the CA SPHERE accounting automation platform.

## Requirements
- Node.js 18.18+ (Node 20 LTS recommended)
- npm

## Setup
```bash
npm install
```

Copy `.env.example` to `.env` and set your backend URL:
```env
VITE_API_BASE_URL=http://localhost:8000
VITE_SUPABASE_URL=
VITE_SUPABASE_ANON_KEY=
```

Start the development server:
```bash
npm run dev
```
Open the URL printed by Vite (normally http://localhost:5173).

Create a production build:
```bash
npm run build
```

## Included
- Responsive dashboard with summary cards, chart and recent activity
- Sidebar navigation and top navbar
- Autonomous agent and CA co-pilot directories
- Shared agent workspace: client selection, file upload, validation, processing status, results, exceptions and report download
- Client management, processing history and reports pages
- API service with configurable base URL and graceful demo-mode fallback
- Optional Supabase client configuration

## Backend integration notes
The UI is wired to try conventional endpoints under `/api`. Your current FastAPI route paths may differ. Update `src/services/api.ts` to match the actual routes exposed by your backend. Until endpoints are available, the app uses demo data so you can build and test the UI.

The dashboard's demo metrics are illustrative and must not be treated as actual business records. Do not upload confidential client documents until authentication, authorization, secure file storage, tenant isolation and production safeguards are implemented.


## Module navigation

All 12 module cards open dedicated workspace routes:

- Autonomous Agents: `/autonomous-agents/<module-slug>`
- CA Co-Pilots: `/copilots/<module-slug>`

Each workspace includes breadcrumb navigation, links back to its module directory and Dashboard, document selection, local validation, processing status, a results preview, and report export. The workspace displays a demo notice because a successful UI flow does not prove that a live backend processed the documents. Connect and test each matching API endpoint before using real client data.
