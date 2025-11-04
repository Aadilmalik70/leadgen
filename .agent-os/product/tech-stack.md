# Technical Stack

> Last Updated: 2025-11-04
> Version: 1.1.0
> Positioning: AI SDR Employee (Inspired by Floworks AI)

## Application Framework

**Python 3.8+** with **FastAPI 0.104.1**
- Modern async Python web framework
- High-performance ASGI server via Uvicorn 0.24.0
- Type-safe request/response handling with Pydantic 2.0.0+
- RESTful API design for frontend-backend communication

## Database System

**Supabase** (PostgreSQL-based backend-as-a-service)
- Supabase Python Client 2.12.0
- PostgreSQL database with 3 core tables:
  - `clients`: Client configuration and email personas
  - `leads`: Prospect data with Apollo + web research JSON fields
  - `emails`: Generated email content with metadata
- Foreign key constraints for referential integrity
- JSON/JSONB columns for rich enrichment data storage
- Indexed queries for performance optimization

## Frontend Framework

**React 19.1.1** with **TypeScript 5.9.3**
- Modern React with hooks and functional components
- Vite 7.1.7 as build tool and dev server
- React Router 7.9.4 for client-side routing
- Type-safe component development with strict TypeScript

## State Management

**TanStack Query 5.90.5** (server state) + **Zustand 5.0.8** (global state)
- TanStack Query for server state management, caching, and synchronization
- Zustand for lightweight global state management
- Axios 1.13.1 as HTTP client for API requests

## CSS Framework

**Tailwind CSS 4.1.16**
- Utility-first CSS framework
- Responsive design system
- Custom configuration for brand consistency

## UI Component Strategy

**Custom Components** with **React Hook Form 7.65.0** and **Zod 4.1.12**
- React Hook Form for performant form handling
- Zod for schema validation and type safety
- React Dropzone 14.3.8 for CSV file uploads
- React Hot Toast 2.6.0 for notifications

## Icon Library

**Lucide React 0.548.0**
- Modern icon library with React components
- Consistent visual language across UI

## AI/LLM Framework

**LangChain 0.1.0** with **LangChain OpenAI 0.0.2**
- LLM orchestration and prompt management
- LangChain Community 0.0.10 for additional tools
- OpenAI GPT-4o-mini for email generation (temperature: 0.85)
- Context-aware prompt engineering with structured sections

## Agentic Architecture (Phase 1 - CRITICAL UPGRADE)

**Purpose:** Transform from programmatic scripts to autonomous AI agents (see DEC-010)

**Agent Framework Stack:**
- **LangGraph** (Primary) - State machine for multi-agent workflows, ReAct pattern, cyclic graphs
- **LangChain Agents** - Tool-using agents with memory and callbacks
- **LangChain Tools** - Function calling, retrieval, custom tools integration

**Multi-Agent System:**
```
Orchestration Agent (LangGraph)
    ├─→ Research Agent (decides which pages to scrape, what signals matter)
    ├─→ Hook Agent (selects best hooks based on context + historical performance)
    ├─→ Writing Agent (chooses frameworks, generates emails goal-oriented)
    ├─→ Sending Agent (learns optimal send times, cadence, channel selection)
    └─→ Optimization Agent (learns from outcomes, adjusts all agent strategies)
```

**Agent Capabilities:**
- **Autonomous Decision-Making:** Agents choose strategies, not hardcoded rules
- **Goal-Oriented Behavior:** Pursue "maximize reply rates" through experimentation
- **Tool Use:** Agents call existing Python functions (hooks, frameworks, scraping) as tools
- **Memory Systems:** Short-term (conversation context) + long-term (learned patterns in Supabase)
- **Planning & Reasoning:** Multi-step reasoning to achieve objectives
- **Reflection:** Agents analyze outcomes, update strategies autonomously
- **Inter-Agent Communication:** Message passing and shared memory

**Reinforcement Learning Stack:**
- **Custom Reward Functions:** Reply rate (primary), booking rate, cost efficiency
- **Learning Algorithms:** Bandit algorithms (hook/framework selection), Q-learning (strategy optimization)
- **Tracking:** Store agent decisions + outcomes in Supabase for continuous learning

**Monitoring & Observability:**
- **Agent Decision Logs:** Why did agent choose X? (transparency for debugging)
- **Performance Metrics:** Agent vs. programmatic baseline comparison
- **Cost Tracking:** LLM call costs per agent, per decision
- **Quality Gates:** Agents still respect fail-fast hook score <40 requirement

**Implementation Strategy:**
- **Phase 1A:** Agent wrapper (agents orchestrate existing programmatic code)
- **Phase 1B:** Optimization agent learns from reply data
- **Phase 1C:** Multi-agent collaboration and communication
- **Phase 2:** Replace programmatic components with native agent implementations

## Web Scraping & Research Stack

**Multi-Library Approach:**
- **BeautifulSoup4 4.12.2** - Primary HTML parsing
- **lxml 5.1.0** - Fast XML/HTML processing
- **Requests 2.31.0** - Synchronous HTTP requests
- **aiohttp** (async) - Concurrent scraping (8 simultaneous requests)
- **Selectolax** (optional) - Ultra-fast HTML parser alternative
- **Brotli** - Compression support for modern websites

**Scraping Strategy:**
- Sitemap-first crawling for comprehensive coverage
- Multi-page extraction (homepage, careers, blog, news, case studies, pricing, about)
- DNS analysis for tech stack detection
- Async/await patterns for performance

## Email Automation Stack

**SMTP Providers:**
- **Primary:** Brevo (formerly Sendinblue)
- **Fallback:** Zeptomail

**Email Validation:**
- **email-validator ≥2.0.0** - Email format validation

**Reply Checking:**
- **IMAP:** Zoho email account for reply detection

**Features:**
- Batch sending (configurable limits, default: 50/batch)
- Status tracking (pending, sent, replied, bounced, error)
- Graceful fallback between providers

## Data Processing

**Pandas 2.1.4**
- CSV processing and data manipulation
- Apollo.io export handling with 60+ field extraction
- Data cleaning and normalization
- Batch processing and de-duplication

## Environment Management

**Python-dotenv 1.0.0**
- Environment variable configuration
- Secure credential management
- Multi-environment support (.env.example template provided)

## Application Hosting

**Not yet deployed** (development phase)
- Planned: Cloud hosting (AWS/GCP/Azure) or PaaS (Render, Railway, Fly.io)
- Requirements: Python 3.8+ runtime, PostgreSQL-compatible database

## Database Hosting

**Supabase Cloud**
- Managed PostgreSQL database
- Automatic backups
- Real-time subscriptions (available for future features)
- Built-in authentication (available for future multi-user features)

## Asset Hosting

**Not yet configured** (development phase)
- Planned: CDN for static assets (Cloudflare, AWS CloudFront)
- Frontend build artifacts deployment

## Multi-Channel Outreach Stack (Phase 1 - Planned)

**LinkedIn Integration:**
- **LinkedIn API** or **Phantombuster/Apify** - Automated LinkedIn outreach
- **Connection Request Automation** - Personalized connection notes
- **InMail Campaigns** - For premium prospect outreach
- **Profile Scraping** - Automated data collection from LinkedIn profiles
- **Activity Monitoring** - Track posts, job changes, company updates

**Implementation Strategy:**
- Phase 1: LinkedIn API integration (if approved access granted)
- Fallback: Third-party automation tools (Phantombuster, Apify) with browser automation
- Multi-channel sequencing engine: Email → LinkedIn → Email cadences

## Intent Data & Contact Database (Phase 6 - Planned)

**Intent Data Providers:**
- **Bombora** - Company surge intent data (keyword research tracking)
- **6sense** - Predictive intent and account engagement
- **TechTarget** - Technology purchase intent signals

**Contact Database Partners:**
- **ZoomInfo API** - 100M+ B2B contacts, firmographic data
- **Apollo.io API** - Enrichment and verification
- **Clearbit API** - Company and contact enrichment
- **NeverBounce / ZeroBounce** - Email verification services

**Target:** Build 50M+ proprietary contact database (vs. Floworks' 700M)

## AI RevOps Analytics (Phase 6 - Planned)

**Predictive Analytics Stack:**
- **Python ML Libraries** - scikit-learn, Prophet (time-series forecasting)
- **TensorFlow / PyTorch** - Deep learning for pattern recognition
- **Pandas / NumPy** - Data analysis and feature engineering
- **Plotly / D3.js** - Interactive visualization dashboards

**Features:** Revenue forecasting, pipeline velocity analysis, performance insights, quota attainment predictions

## Deployment Solution

**Not yet configured** (development phase)
- Planned: CI/CD pipeline (GitHub Actions, GitLab CI)
- Containerization consideration (Docker for consistent environments)

## Code Repository

**GitHub** (assumed based on git status)
- Repository URL: [To be added]
- Version control: Git
- Current branch: `main`
- Clean working directory (no uncommitted changes)

## Development Tools

**Build Tools:**
- Vite 7.1.7 (frontend bundler and dev server)
- Node.js package manager (npm/yarn/pnpm)

**Type Safety:**
- TypeScript 5.9.3 (strict mode)
- Pydantic 2.0.0+ (Python runtime validation)
- Zod 4.1.12 (JavaScript/TypeScript schema validation)

**Data Management:**
- TanStack Table 8.21.3 (advanced table features for lead management UI)

## Architecture Overview

```
┌─────────────────────────────────────────────────────┐
│         Frontend (React + TypeScript + Vite)        │
│              Port: 5173 (development)                │
└────────────┬────────────────────────────────────────┘
             │ HTTP/REST API
┌────────────▼────────────────────────────────────────┐
│          FastAPI Backend (Python 3.8+)              │
│              Port: 8000 (planned)                   │
└────────────┬────────────────────────────────────────┘
             │
             ├──────────────────┬──────────────────────┬──────────────────┐
             │                  │                      │                  │
┌────────────▼────────┐ ┌──────▼──────────┐ ┌────────▼────────┐ ┌──────▼──────────┐
│  Python Scripts     │ │   LangChain +   │ │  Web Scraping   │ │ Email Automation│
│  (Processing        │ │   OpenAI GPT    │ │  (BeautifulSoup,│ │ (Brevo/Zeptomail│
│   Engine)           │ │   (4o-mini)     │ │   aiohttp)      │ │  + Zoho IMAP)   │
└─────────────────────┘ └─────────────────┘ └─────────────────┘ └─────────────────┘
             │
┌────────────▼────────────────────────────────────────┐
│         Supabase (PostgreSQL Database)              │
│   clients | leads (JSON) | emails (JSON)           │
└─────────────────────────────────────────────────────┘
```

## Technology Decisions

### Why FastAPI?
- Modern async Python framework ideal for AI/LLM applications
- Automatic API documentation (OpenAPI/Swagger)
- High performance with Uvicorn ASGI server
- Native Pydantic integration for type safety

### Why React + TypeScript?
- Industry-standard frontend framework with massive ecosystem
- TypeScript provides compile-time type safety
- Excellent developer experience with Vite HMR
- Strong typing reduces runtime errors in complex UI

### Why Supabase?
- PostgreSQL reliability with modern developer experience
- Built-in real-time subscriptions for future features
- Authentication system ready for multi-user expansion
- Cost-effective for startups (generous free tier)
- JSON/JSONB support ideal for enrichment data storage

### Why LangChain + LangGraph for Agents?
- **LangChain:** Standardized LLM orchestration, prompt management, tool-use patterns
- **LangGraph:** State machines for complex multi-agent workflows, cyclic agent interactions
- **Agent Ecosystem:** ReAct pattern, memory systems, multi-agent coordination built-in
- **Model Flexibility:** Easy switching between GPT-4o-mini, GPT-4, Claude for different agents
- **Community Patterns:** AutoGPT, BabyAGI, CrewAI patterns available as references
- **Production-Ready:** LangSmith for agent monitoring, debugging, observability

### Why Sitemap-First Scraping?
- Comprehensive coverage vs. basic homepage scraping
- Discovers hidden pages (careers, news, case studies)
- Structured navigation reduces missed content
- 5x deeper research context than competitors

### Why GPT-4o-mini?
- Cost-effective: ~80% cheaper than GPT-4
- Sufficient quality for structured email generation
- Fast inference for real-time processing
- Easy upgrade path to GPT-4 if needed

## Version Management

**Dependencies Specified in:**
- Backend: `requirements.txt` (Python packages with exact versions)
- Frontend: `package.json` (Node packages with caret ranges)

**Version Control Strategy:**
- Exact versions for Python (reproducible environments)
- Caret ranges for Node.js (allow patch updates)
- Lock files recommended: `requirements.txt` + `package-lock.json`
