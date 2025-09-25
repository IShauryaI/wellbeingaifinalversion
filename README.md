# Wellbeing AI Platform — Personalized Health & Wellness Assistant

[![Build Status](https://img.shields.io/github/workflow/status/IShauryaI/wellbeingaifinalversion/CI)](https://github.com/IShauryaI/wellbeingaifinalversion/actions)
[![License](https://img.shields.io/github/license/IShauryaI/wellbeingaifinalversion)](LICENSE)
[![Demo](https://img.shields.io/badge/demo-live-brightgreen)](https://wellbeingai-demo.vercel.app)

## Overview

An AI-powered wellness platform that provides personalized health recommendations, mental wellbeing insights, and lifestyle guidance. The application leverages machine learning algorithms to analyze user data and deliver tailored wellness strategies for improved physical and mental health outcomes.

## Features

- **Personalized Recommendations** - AI-driven health and wellness suggestions based on user profile
- **Mental Health Support** - Mood tracking, stress management, and mindfulness resources
- **Lifestyle Analytics** - Sleep patterns, activity tracking, and wellness metrics
- **Interactive Dashboard** - Real-time insights with intuitive data visualizations
- **Progress Tracking** - Goal setting and achievement monitoring
- **Responsive Design** - Seamless experience across all devices

## Tech Stack

**Frontend**: TypeScript, React 18, Vite  
**UI Framework**: Tailwind CSS, shadcn/ui  
**State Management**: React Hook Form, Context API  
**Data Visualization**: Recharts, Custom Charts  
**AI/ML**: TensorFlow.js, Custom Recommendation Engine  
**Build Tool**: Vite with SWC  
**Deployment**: Vercel

## Architecture

```mermaid
graph TB
    A[React Frontend] --> B[AI Recommendation Engine]
    A --> C[User Analytics]
    A --> D[Health Data Processing]
    B --> E[Machine Learning Models]
    B --> F[Personalization Layer]
    C --> G[Progress Tracking]
    C --> H[Wellness Metrics]
    D --> I[Data Validation]
    D --> J[Privacy Protection]
    E --> K[TensorFlow.js]
    F --> L[User Preferences]
```

## Getting Started

### Prerequisites
- Node.js 18+
- npm, yarn, or pnpm
- Modern web browser with JavaScript enabled

### Installation & Setup
```bash
# Clone the repository
git clone https://github.com/IShauryaI/wellbeingaifinalversion.git

# Navigate to project directory
cd wellbeingaifinalversion

# Install dependencies
npm install

# Start development server
npm run dev
```

### Available Scripts
```bash
npm run dev        # Start development server
npm run build      # Build for production
npm run lint       # Run ESLint
npm run preview    # Preview production build
npm run test       # Run unit tests
```

## Development

### Local Development
The application runs on `http://localhost:5173` with hot module replacement for rapid development.

### Testing
```bash
# Run unit tests
npm test

# Run tests in watch mode
npm run test:watch

# Generate coverage report
npm run test:coverage
```

## Deployment

**Production**: Automated deployment via Vercel/Netlify on push to `main`  
**Staging**: Feature branch deployments for testing  
**Local Preview**: Use `npm run preview` after building

## Configuration

### Environment Variables
Create a `.env.local` file:
```bash
VITE_APP_NAME="Wellbeing AI Platform"
VITE_API_BASE_URL="https://api.wellbeingai.com"
VITE_ANALYTICS_ID="your-analytics-id"
VITE_AI_MODEL_VERSION="v2.1"
```

### AI Model Configuration
- **Recommendation Engine**: Located in `src/ai/recommendation.ts`
- **Health Scoring**: Custom algorithms in `src/utils/healthScore.ts`
- **Privacy Settings**: Data handling configuration in `src/config/privacy.ts`

## Features Deep Dive

### AI Recommendations
- Personalized wellness suggestions based on user behavior patterns
- Machine learning-powered content curation
- Adaptive algorithms that improve with user feedback

### Health Analytics
- Comprehensive health metrics tracking
- Trend analysis and predictive insights
- Integration with wearable devices (future enhancement)

### Privacy & Security
- End-to-end encryption for sensitive health data
- GDPR and HIPAA compliance considerations
- Local data processing to minimize server exposure

## Performance Metrics

- **Page Load Speed**: < 2s initial load
- **AI Response Time**: < 500ms for recommendations
- **Accessibility Score**: WCAG 2.1 AA compliant
- **Mobile Performance**: 90+ Lighthouse score

## Roadmap

- [ ] Integration with fitness wearables (Apple Health, Google Fit)
- [ ] Advanced AI models for mental health assessment
- [ ] Social features for community wellness support
- [ ] Telehealth integration for professional consultations
- [ ] Multi-language support for global accessibility

## Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on:
- Code style and standards
- Feature development process
- Testing requirements
- Documentation updates

## License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.

## Acknowledgments

- Health data insights from WHO and CDC guidelines
- AI model architecture inspired by healthcare research
- UI/UX design principles from accessibility standards
- Open-source wellness community contributions