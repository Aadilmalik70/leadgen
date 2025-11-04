# ProspectBot - AI Development Guide

This file provides context and instructions for AI assistants (Claude, Cursor) working on the ProspectBot codebase.

## Agent OS Documentation

### Product Context
- **Mission & Vision:** @.agent-os/product/mission.md
- **Technical Architecture:** @.agent-os/product/tech-stack.md
- **Development Roadmap:** @.agent-os/product/roadmap.md
- **Decision History:** @.agent-os/product/decisions.md

### Development Standards
- **Code Style:** @~/.agent-os/standards/code-style.md
- **Best Practices:** @~/.agent-os/standards/best-practices.md

### Project Management
- **Active Specs:** @.agent-os/specs/
- **Spec Planning:** Use `@~/.agent-os/instructions/create-spec.md`
- **Tasks Execution:** Use `@~/.agent-os/instructions/execute-tasks.md`

## Workflow Instructions

When asked to work on this codebase:

1. **First**, check @.agent-os/product/roadmap.md for current priorities
2. **Then**, follow the appropriate instruction file:
   - For new features: @~/.agent-os/instructions/create-spec.md
   - For tasks execution: @~/.agent-os/instructions/execute-tasks.md
3. **Always**, adhere to the standards in the files listed above

## Important Notes

- Product-specific files in `.agent-os/product/` override any global standards
- User's specific instructions override (or amend) instructions found in `.agent-os/specs/...`
- Always adhere to established patterns, code style, and best practices documented above.

## ProspectBot-Specific Context

### Project Overview
**ProspectBot** is an **autonomous AI Sales Development Representative (AI SDR Employee)** competing directly with Floworks AI. Positions as your first AI employee that works 24/7, researching prospects, generating personalized outreach, and executing multi-channel campaigns (email + LinkedIn) autonomously. Main processing engine is in `local_agent_refined.py` (v5.0).

### Competitive Positioning (vs. Floworks AI)
- **Same:** AI SDR Employee, email + LinkedIn, continuous learning, $500-$2,000/month pricing
- **Better:** 15+ hooks (vs. standard), 15+ frameworks (vs. templates), 30+ case studies, sitemap-first scraping (5x deeper), fail-fast quality gates (15%+ reply vs. Floworks' 9% booking)
- **Different:** Open architecture (works with Apollo/Clay/custom data sources) vs. proprietary $500/month database lock-in
- **Tagline:** "AI SDR Employee with superior personalization depth—works with your existing data sources"

### Key Components
- **Core Processing:** `local_agent_refined.py` (main orchestration)
- **Hook Generation:** `hook_generator.py` (15+ hook types)
- **Email Frameworks:** `email_frameworks.py` (15+ structures)
- **Case Studies:** `case_study_library.py` (30+ studies)
- **Personalization:** `personalization_context_builder.py`
- **Web Scraping:** `advance_scraper.py` (sitemap-first)
- **Email Automation:** `email_automation.py` (Brevo/Zeptomail/Zoho)

### Current Development Focus (CRITICAL - Phase 1)

**Phase 1: Agentic AI SDR Employee** (See roadmap.md, DEC-010 for architectural rationale)

**🚨 CRITICAL ARCHITECTURAL SHIFT: Programmatic → Agentic (DEC-010)**
Transform from hardcoded scripts to autonomous AI agents that make decisions, learn from outcomes, and improve without human intervention.

**Phase 1A: Agent Wrapper Foundation (2-3 weeks) `URGENT`**
- **Orchestration Agent** (LangGraph): Makes autonomous decisions (which hooks? which framework? scraping depth?)
- **Agent-Tool Integration**: Wrap existing Python functions as LangChain tools
- **Quality Gates**: Agents respect fail-fast hook score <40, human override capability

**Phase 1B: Optimization Agent & Learning (2-3 weeks) `URGENT`**
- **Optimization Agent**: Reinforcement learning from reply data (adjust hook/framework weights)
- **Memory Systems**: Short-term (per lead) + long-term (learned patterns in Supabase)
- **Continuous Learning**: Store agent decisions + outcomes for improvement

**Phase 1C: Multi-Agent Collaboration (2-3 weeks)**
- **5 Specialized Agents**: Research, Hook, Writing, Sending, Optimization
- **Inter-Agent Communication**: Message passing, shared memory, coordination
- **Goal-Oriented**: Agents pursue "maximize reply rates" through experimentation

**Phase 1D: LinkedIn Multi-Channel (2-3 weeks)**
- **LinkedIn Integration**: Connection requests, InMail, profile scraping
- **Multi-Channel Coordination**: Sending Agent learns email vs. LinkedIn sequencing

**Strategic Goal:** Achieve true "AI Employee" autonomy through agentic architecture + close capability gap with Floworks AI.

### Type Safety Requirements
- **Python:** Type hints on all function signatures, Pydantic models for validation
- **TypeScript:** Strict mode enabled, Zod for runtime validation
- Avoid `any`/`Any` types without justification

### Code Review Standards
- All changes via pull requests (no direct commits to `main`)
- Minimum 1 reviewer approval
- Type safety, error handling, security review required
- See decisions.md (DEC-008) for complete checklist

### Architecture Principles
- **Agentic Architecture:** Autonomous AI agents (not programmatic scripts) make decisions, learn from outcomes, improve without code changes (see DEC-010) `CRITICAL`
- **Multi-Agent System:** 5 specialized agents (Research, Hook, Writing, Sending, Optimization) coordinated by Orchestration Agent via LangGraph
- **Goal-Oriented Behavior:** Agents pursue "maximize reply rates" through experimentation, discovering novel strategies
- **Fail-Fast Quality Gates:** Agents respect hook score <40 rejection (see DEC-003)
- **Sitemap-First Scraping:** Research Agent autonomously decides scraping depth (see DEC-002)
- **Framework Diversity:** Writing Agent dynamically generates emails, not templates (see DEC-004)
- **Cost Efficiency:** GPT-4o-mini for most agents, GPT-4 for complex reasoning (see DEC-006)

### Important Decisions
Key architectural and product decisions documented in `.agent-os/product/decisions.md`:
- **DEC-010: Agentic architecture vs. programmatic scripts** `NEW - CRITICAL ARCHITECTURE`
  - Transform from hardcoded logic to autonomous AI agents
  - Multi-agent system: Orchestration, Research, Hook, Writing, Sending, Optimization agents
  - Agents make decisions, learn from outcomes, discover novel strategies
  - Phase 1A-D: Agent wrapper → optimization → multi-agent → LinkedIn (6-8 weeks)
  - TRUE "AI Employee" autonomy vs. tools requiring human operation
- **DEC-009: AI SDR Employee positioning vs. Floworks AI** `STRATEGIC`
  - Reposition from "platform" to "AI Employee"
  - Compete directly with Floworks AI through superior agentic architecture
  - Differentiate: Agentic vs. programmatic, 15+ hooks/frameworks, open architecture
  - Pricing: $500-$2,000/month (competitive with Floworks $500 tier)
- DEC-002: Sitemap-first scraping (Research Agent autonomously decides depth)
- DEC-003: Fail-fast quality gates (agents respect hook score <40)
- DEC-004: 15+ frameworks (Writing Agent generates dynamically, not templates)
- DEC-005: LangChain + LangGraph for agent orchestration
- DEC-006: GPT-4o-mini for agents (cost efficiency)
- DEC-007: Target sales teams (higher ARPU, lower churn)
- DEC-008: Type safety and code review standards

### Getting Started
1. Read `README.md` for setup instructions
2. Review `.agent-os/product/mission.md` to understand product vision
3. Check `.agent-os/product/roadmap.md` for current phase priorities
4. Reference `.agent-os/product/decisions.md` for architectural context
5. Set up environment: Python 3.8+, Node.js for frontend, Supabase credentials in `.env`

### Testing
- Currently in manual testing phase
- Future: Unit tests with pytest (Python), Vitest (TypeScript)
- Future: E2E tests with Playwright

### Deployment
- Not yet deployed (development phase)
- Planned: Cloud hosting (AWS/GCP/Azure) or PaaS (Render, Railway)
- FastAPI backend + React frontend + Supabase PostgreSQL

## Questions or Issues?
- Check roadmap.md for planned features before proposing new functionality
- Review decisions.md to understand why certain technical choices were made
- Follow type safety and code review standards (DEC-008) for all contributions
