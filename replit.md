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
- **Database Provider**: Replit PostgreSQL (managed PostgreSQL service)
- **Database Driver**: postgres-js for direct PostgreSQL connections
- **Schema Management**: Drizzle Kit for schema evolution (`npm run db:push` for migrations)
- **Fallback Storage**: In-memory storage implementation for development/testing without database
- **Session Management**: PostgreSQL session store using connect-pg-simple
- **Migration Note**: Database is portable - can migrate to any PostgreSQL provider (Supabase, Neon, AWS RDS) by changing DATABASE_URL

### Authentication and Authorization
- **Session-based Authentication**: Express sessions with PostgreSQL session storage
- **User Management**: Basic user schema with username/password authentication
- **Security**: Credential-based authentication with planned expansion for OAuth providers

### External Dependencies
- **Database**: Replit PostgreSQL with postgres-js driver for database connectivity
- **Email Integration**: mailto links for demo requests and contact forms (planned expansion to proper email service)
- **Image Assets**: Unsplash for placeholder images and visual content
- **Font Integration**: Google Fonts (Inter) for typography
- **Icon Library**: Font Awesome for comprehensive iconography
- **Development Tools**: Replit-specific plugins for cartographer and runtime error handling

### Data Collection and Analytics
- **Comprehensive Assessment Schema**: `nutritionalAssessments` table captures:
  - User demographics (age ranges, sex, ethnicity, region, goals)
  - Complete dietary profile (diet type, food preferences, consumption patterns)
  - Female-specific health data (pregnancy, menstruation, lactation)
  - Lifestyle factors (exercise, sleep, stress, hydration)
  - Medical history and medication use
  - Physical symptoms and health indicators
  - AI predictions for Iron, Zinc, and 6 other nutrient deficiencies
  - Risk categorization (high/moderate/low risk nutrients)
  - Activated risk factors per nutrient
  - User journey analytics (completion time, questions answered/skipped)
  - Raw quiz responses (complete JSON backup for analysis)
- **Analysis Version Tracking**: All assessments tagged with analysis algorithm version for research comparability
- **Export-Ready Format**: All data structured for CSV export and statistical analysis

### Third-party Integrations
- **Planned Integrations**:
  - Wearable device APIs for health data collection
  - Local grocery store APIs for inventory and ordering
  - Payment processing for subscription and marketplace transactions
  - Lab result APIs for enhanced nutritional screening
  - Mapping services for local vendor discovery

## Recent Changes (October 15, 2025)

### Database Migration to Replit PostgreSQL
- ✅ **Successfully migrated** from Supabase to Replit PostgreSQL
- ✅ **Database connection working** with postgres-js driver
- ✅ **Schema deployed** with comprehensive nutritional assessment tracking
- ✅ **Data persistence verified** - all quiz submissions saved to `nutritional_assessments` table
- ✅ **Analysis version field expanded** from varchar(10) to varchar(50) to support full version strings
- ✅ **Tested end-to-end** - Quiz completion → Analysis → Database storage all functioning correctly

### Database Structure
**Main Tables:**
1. `users` - User authentication (username/password)
2. `quiz_responses` - Legacy table for backward compatibility
3. `nutritional_assessments` - **Primary analytics table** capturing:
   - 60+ structured fields from quiz responses
   - AI-generated deficiency probabilities for Iron, Zinc, and 6 other nutrients
   - Risk categorization and activated risk factors
   - Complete raw JSON backup of all quiz data
   - Timestamps for temporal analysis

**Migration Path:**
- Database is portable via standard PostgreSQL dump/restore
- Schema-agnostic: Works with any PostgreSQL 12+ provider
- To migrate: Export data → Update DATABASE_URL → Import data → Run `npm run db:push`