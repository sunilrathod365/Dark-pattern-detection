# Dark Pattern Detection Frontend

Modern Next.js frontend for the Dark Pattern Detection system with TypeScript and Tailwind CSS.

## Features

- 🎨 Beautiful, responsive UI with dark mode support
- 📁 Drag-and-drop image upload
- 🌐 URL analysis with automatic screenshot capture
- 📊 Real-time analysis results with visual annotations
- 🎯 Detailed pattern cards with confidence scores
- 📈 Pattern statistics and severity breakdown
- ⚡ Fast, optimized performance

## Setup

### Prerequisites
- Node.js 18+ and npm
- Backend API running on `http://localhost:8000`

### Installation

1. Install dependencies:
```bash
npm install
```

2. Create `.env.local` file (optional):
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
```

3. Run development server:
```bash
npm run dev
```

4. Open browser:
```
http://localhost:3000
```

## Project Structure

```
frontend/
├── src/
│   ├── app/                    # Next.js app directory
│   │   ├── layout.tsx         # Root layout
│   │   ├── page.tsx           # Landing page
│   │   └── analyze/
│   │       └── page.tsx       # Analysis page
│   ├── components/            # React components
│   │   ├── ui/               # Reusable UI components
│   │   │   ├── Button.tsx
│   │   │   ├── Card.tsx
│   │   │   ├── Input.tsx
│   │   │   └── Badge.tsx
│   │   ├── UploadZone.tsx    # File upload
│   │   ├── URLInput.tsx      # URL input
│   │   ├── PatternCard.tsx   # Pattern display
│   │   ├── ResultsViewer.tsx # Results display
│   │   └── Dashboard.tsx     # Statistics
│   ├── lib/                  # Utilities and API
│   │   ├── types.ts         # TypeScript types
│   │   ├── api.ts           # API client
│   │   └── utils.ts         # Helper functions
│   └── styles/
│       └── globals.css      # Global styles
├── public/                   # Static assets
├── package.json
├── tsconfig.json
├── tailwind.config.js
└── next.config.js
```

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm start` - Start production server
- `npm run lint` - Run ESLint

## Pages

### Landing Page (`/`)
- Hero section with project overview
- Feature highlights
- Dark pattern types showcase
- Call-to-action buttons

### Analysis Page (`/analyze`)
- Upload image or enter URL
- Real-time analysis with loading states
- Results display with pattern cards
- Severity breakdown and statistics

## Components

### UI Components
- **Button**: Reusable button with variants and loading states
- **Card**: Container component with hover effects
- **Input**: Form input with label and error handling
- **Badge**: Tag component with severity-based coloring

### Feature Components
- **UploadZone**: Drag-and-drop file upload
- **URLInput**: URL input with validation
- **PatternCard**: Display individual dark pattern detections
- **ResultsViewer**: Show analysis results with summary
- **Dashboard**: Display pattern statistics

## API Integration

The frontend communicates with the backend API using axios:

```typescript
import { apiClient } from '@/lib/api';

// Analyze image
const result = await apiClient.analyzeImage(file);

// Analyze URL
const result = await apiClient.analyzeURL(url);

// Check health
const health = await apiClient.checkHealth();
```

## Styling

- **Framework**: Tailwind CSS
- **Font**: Inter (Google Fonts)
- **Color Scheme**: Custom palette with primary, danger, and warning colors
- **Dark Mode**: Automatic based on system preference
- **Animations**: Fade-in, slide-up, and custom transitions

## Environment Variables

Create `.env.local`:

```bash
# API Base URL (default: http://localhost:8000)
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Production Build

```bash
# Build the application
npm run build

# Start production server
npm start
```

## Deployment

### Vercel (Recommended)
```bash
vercel deploy
```

### Docker
```bash
docker build -t dark-pattern-frontend .
docker run -p 3000:3000 dark-pattern-frontend
```

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)

## Notes

- Ensure backend API is running before starting frontend
- First analysis may take longer due to model loading
- Maximum image size: 10MB
- Supported formats: JPG, PNG, WEBP
