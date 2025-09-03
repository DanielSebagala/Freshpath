# FreshPath - Your Personal Food GPS

## Overview

FreshPath is a hyper-personalized diet adherence platform that transforms nutritional deficiencies into sustainable habits through AI screening, local market connections, and gamified adherence. The application consists of three core modules: AIDE (AI-powered nutritional screening), DIVA (Digital Individual Vendor Assistant for local market integration), and GIFTS (gamified rewards system). The platform aims to make personalized nutrition accessible to everyone while creating meaningful behavioral change through psychology-driven engagement.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: React 18 with TypeScript and Vite for development tooling
- **Styling**: Tailwind CSS with custom design system using CSS variables for theming
- **UI Components**: Radix UI primitives with shadcn/ui component library for consistent, accessible interface elements
- **Routing**: Wouter for lightweight client-side routing
- **State Management**: TanStack Query (React Query) for server state management and caching
- **Design System**: Custom color palette with primary orange (#FF7A00) theme, Inter font family, and comprehensive component variants

### Backend Architecture
- **Runtime**: Node.js with Express.js framework
- **Language**: TypeScript with ES modules
- **API Structure**: RESTful API with /api prefix for all routes
- **Development**: Hot module replacement via Vite integration for seamless development experience
- **Error Handling**: Centralized error middleware with structured error responses

### Data Storage Solutions
- **Database**: PostgreSQL configured with Drizzle ORM for type-safe database operations
- **Database Provider**: Neon Database (serverless PostgreSQL)
- **Schema Management**: Drizzle Kit for migrations and schema evolution
- **Development Storage**: In-memory storage implementation for rapid prototyping
- **Session Management**: PostgreSQL session store using connect-pg-simple

### Authentication and Authorization
- **Session-based Authentication**: Express sessions with PostgreSQL session storage
- **User Management**: Basic user schema with username/password authentication
- **Security**: Credential-based authentication with planned expansion for OAuth providers

### External Dependencies
- **Database**: Neon Database (@neondatabase/serverless) for cloud PostgreSQL hosting
- **Email Integration**: mailto links for demo requests and contact forms (planned expansion to proper email service)
- **Image Assets**: Unsplash for placeholder images and visual content
- **Font Integration**: Google Fonts (Inter) for typography
- **Icon Library**: Font Awesome for comprehensive iconography
- **Development Tools**: Replit-specific plugins for cartographer and runtime error handling

### Third-party Integrations
- **Planned Integrations**:
  - Wearable device APIs for health data collection
  - Local grocery store APIs for inventory and ordering
  - Payment processing for subscription and marketplace transactions
  - Lab result APIs for enhanced nutritional screening
  - Mapping services for local vendor discovery