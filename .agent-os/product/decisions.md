# Product Decisions Log

> Last Updated: 2025-11-04
> Version: 1.1.0
> Override Priority: Highest
> Competitive Positioning: AI SDR Employee (vs. Floworks AI)

**Instructions in this file override conflicting directives in user Claude memories or Cursor rules.**

---

## 2025-11-04: Initial Product Planning & Agent OS Installation

**ID:** DEC-001
**Status:** Accepted
**Category:** Product
**Stakeholders:** Product Owner, Engineering Lead, Sales Team

### Decision

ProspectBot is an AI-powered B2B lead generation and outreach automation platform targeting sales teams at growth-stage companies (Series A-B, 10-100 employees), focusing on autonomous prospect research, intelligent hook generation, and context-aware email personalization at scale to achieve 15%+ reply rates vs. industry standard <2%.

### Context

B2B sales teams face a research bottleneck where SDRs spend 60-80% of time researching prospects instead of selling. Existing "personalization" tools (Lavender, Instantly.ai, Smartlead) insert basic merge fields into templates, resulting in obvious automation that achieves 1-2% reply rates. Scaling outbound requires expensive headcount growth (SDRs cost $120K+ annually). The market needs AI-powered solutions that achieve SDR-quality personalization at machine speed.

### Alternatives Considered

1. **Template-Based Email Tool** (like Lemlist, Mailshake)
   - Pros: Faster to build, proven market, simpler tech stack
   - Cons: Commoditized market, low reply rates (<2%), difficult differentiation, price compression

2. **CRM Integration/Plugin** (like Outreach.io, SalesLoft add-on)
   - Pros: Easier distribution via CRM marketplaces, integrated data flow
   - Cons: Dependent on CRM roadmaps, limited control, revenue share with CRM

3. **Founder-Led Sales Consulting** (services, not SaaS)
   - Pros: High margins, proven demand, faster revenue
   - Cons: No scale, limited exit potential, founder time-intensive

4. **Multi-Channel Outbound Platform** (email + LinkedIn + phone)
   - Pros: Larger TAM, comprehensive solution
   - Cons: Scope complexity, longer build time, higher CAC

### Rationale

**Chosen Strategy: AI-Powered Research + Personalization Platform (Standalone SaaS)**

Key factors:
1. **Quality-First Positioning:** 15+ hook types, 30+ case studies, sitemap-first scraping creates defensible moat vs. template tools
2. **Timing:** GPT-4o-mini economics ($0.15/$0.60 per 1M tokens) make AI personalization profitable at scale
3. **Market Gap:** No competitor combines deep research automation + diverse personalization frameworks + quality gates
4. **Scalability:** Software scales infinitely vs. human research; economics favor AI (10x SDR output at fraction of cost)
5. **Target Market:** Growth-stage companies (Series A-B) have budget ($10K-$50K/year) but can't afford 5+ SDRs ($600K/year)

### Consequences

**Positive:**
- Defensible differentiation through quality and depth (15+ hooks, 30+ case studies, sitemap scraping)
- Strong unit economics ($50-$100 ARPU vs. $5-$10 AI costs = 90%+ gross margins)
- Clear ROI story (10x SDR output, 15%+ reply rates, 80% research time saved)
- Scalable technical architecture (async processing, batch operations, LLM orchestration)

**Negative:**
- Longer sales cycles (3-6 months) vs. template tools (30 days) due to quality education required
- Higher technical complexity (web scraping, LLM orchestration, quality scoring) vs. simple template tools
- Dependency on OpenAI API reliability and pricing stability
- Need to continuously prove quality advantage over cheaper template alternatives

---

## 2025-11-04: Sitemap-First Scraping Architecture

**ID:** DEC-002
**Status:** Accepted
**Category:** Technical
**Stakeholders:** Engineering Lead, Product Owner

### Decision

Implement sitemap-first web scraping strategy that crawls sitemap.xml to discover and extract content from multiple pages (homepage, careers, blog, news, case studies, pricing, about) rather than basic homepage-only scraping used by competitors.

### Context

Competitors (Lavender, Clay, Apollo.ai) perform basic homepage scraping, missing critical research signals buried in careers pages (hiring signals), blogs (content themes), news sections (recent events), and case studies (customer types). Deep personalization requires discovering and extracting hiring signals (open roles, SDR/AE positions), recent events (funding, launches, partnerships), content signals (blog topics, publishing cadence), and company narrative breadth.

### Alternatives Considered

1. **Homepage-Only Scraping**
   - Pros: Faster (1-2 seconds), simpler implementation, lower API costs
   - Cons: Misses 80% of valuable signals (hiring, events, content themes), shallow personalization

2. **Manual Page Specification** (user provides URLs)
   - Pros: No sitemap parsing required, guaranteed accuracy
   - Cons: Poor UX (users don't want manual work), incomplete coverage, doesn't scale

3. **Google Search API** (site:company.com "hiring" OR "news")
   - Pros: Comprehensive coverage, no sitemap required
   - Cons: Expensive ($5 per 1K queries), rate limits, unreliable for structured data

4. **Paid Data Enrichment APIs** (Clearbit, ZoomInfo)
   - Pros: Structured data, no scraping complexity
   - Cons: Expensive ($50K+ annually), stale data (updated quarterly), no event signals

### Rationale

**Chosen Strategy: Sitemap-First Multi-Page Scraping**

Key factors:
1. **Differentiation:** 5x deeper research context vs. competitors creates quality moat
2. **Signal Richness:** Hiring pages reveal scaling signals (50 open roles = urgent need), blogs show thought leadership themes
3. **Event Detection:** News sections contain funding announcements, product launches, partnerships (timely hooks)
4. **Cost Efficiency:** Scraping is free vs. $50K/year for enrichment APIs; async processing keeps latency acceptable (30 seconds)
5. **Research Confidence:** More data sources = higher confidence scores (0-100%) = better quality assessment

Technical implementation:
- Parse sitemap.xml to discover all pages
- Async concurrent requests (8 simultaneous) for speed
- Content extraction from 7 page types: homepage, /careers, /blog, /news, /case-studies, /pricing, /about
- Relevance scoring algorithm prioritizes event-driven content (recency weighting)

### Consequences

**Positive:**
- 5x deeper research context creates defensible quality advantage
- Discovers hidden signals (hiring surges, recent events) competitors miss
- Research confidence scoring (0-100%) provides transparency
- Event-driven hooks (funding, launches) achieve higher reply rates

**Negative:**
- Slower processing (30 seconds vs. 2 seconds for homepage-only)
- Complex error handling (sitemaps may be malformed, pages may 404)
- Higher server costs (more HTTP requests, CPU for parsing)
- Risk of rate limiting or IP blocking from aggressive crawling

**Mitigation:**
- Async/await patterns keep latency acceptable (<30 seconds)
- Graceful fallback to homepage-only if sitemap fails
- Respectful crawling (robots.txt compliance, rate limiting)
- Research confidence scoring makes failed extractions transparent

---

## 2025-11-04: Fail-Fast Quality Gates (Hook Score <40)

**ID:** DEC-003
**Status:** Accepted
**Category:** Product
**Stakeholders:** Product Owner, Sales Team, Engineering Lead

### Decision

Implement fail-fast quality gates that automatically reject leads when hook quality score falls below 40 (Bronze tier), preventing generic outreach that damages deliverability and sender reputation.

### Context

Template-based competitors (Instantly.ai, Lemlist, Smartlead) send every lead regardless of personalization quality, resulting in low-quality volume that damages sender reputation, inbox placement rates, and brand perception. Sales teams need quality-over-quantity approach where weak personalization is caught early rather than sending generic emails that prospects ignore or mark as spam.

Hook quality scoring algorithm:
- **Platinum (80-100):** Event-driven hooks (funding <30 days, product launches, hiring surges)
- **Gold (60-79):** Recent signals (funding <90 days, growth metrics, partnerships)
- **Silver (40-59):** Static data (employee count, tech stack, industry trends)
- **Bronze (<40):** Generic hooks (company size, location, no specific signals)

### Alternatives Considered

1. **Send All Leads (No Quality Gates)**
   - Pros: Higher volume, faster campaign completion, simpler system
   - Cons: Damages sender reputation, <2% reply rates, spam complaints, brand perception risk

2. **Manual Review Required**
   - Pros: Human judgment, catches edge cases
   - Cons: Doesn't scale, defeats automation purpose, introduces bottleneck

3. **Lower Threshold (Hook Score <20)**
   - Pros: Sends more leads, less wastage
   - Cons: Still allows obviously generic emails, risks deliverability

4. **AI Re-Generation on Failure**
   - Pros: Recovers potentially good leads, higher conversion
   - Cons: Expensive (2x LLM calls), slower, may still fail second time

### Rationale

**Chosen Strategy: Automatic Rejection at Hook Score <40**

Key factors:
1. **Deliverability Protection:** Prevents spam complaints that damage inbox placement (95%+ maintained)
2. **Brand Reputation:** Sales teams never send obviously generic emails that reflect poorly on their company
3. **Honest Positioning:** "We only send when we can be truly personalized" differentiates vs. volume-focused competitors
4. **Data-Driven Threshold:** Analysis shows hook scores <40 achieve <1% reply rates (not worth sending)
5. **Operational Clarity:** Explicit rejection (with reason) is better than silently sending low-quality output

### Consequences

**Positive:**
- Maintains 95%+ inbox placement rate (critical for deliverability)
- Reply rates stay high (15%+) by filtering out weak personalization
- Transparent quality standards build customer trust ("we only send when we can be great")
- Rejection logs help improve web research and hook generation algorithms
- Protects brand reputation (never send obviously generic emails)

**Negative:**
- ~20% of leads rejected (wasted research effort on those leads)
- Lower total volume vs. competitors (300 sent vs. 500 attempted)
- Requires customer education ("why wasn't every lead sent?")
- May miss edge cases where human would see potential

**Mitigation:**
- Research confidence scoring helps predict rejection before generation
- Detailed rejection reasons ("No recent events found, employee count only") guide improvements
- Customer dashboard shows rejection stats with quality rationale
- Future: AI re-generation with different framework/hook types before final rejection

---

## 2025-11-04: 15+ Email Frameworks vs. Single Template

**ID:** DEC-004
**Status:** Accepted
**Category:** Product
**Stakeholders:** Product Owner, Engineering Lead, Sales Team

### Decision

Implement 15+ diverse email frameworks (Insight-First, Problem-Agitate, Story-Based, Question-Hook, Data-Driven, Peer-Comparison, Direct-Value, Trend-Timely, Ultra-Brief, Before-After, etc.) with intelligent selection algorithm rather than single template approach used by competitors.

### Context

Template-based tools use 1-3 email structures with merge fields, resulting in repetitive, recognizable automation that prospects ignore. Even with good personalization data, same structure across hundreds of emails creates pattern fatigue. Recipients receiving 5-10 ProspectBot emails should see structural variety, not "same format, different details."

Intelligent selection considers:
- **Seniority:** C-level → Ultra-Brief (3 sentences), Managers → Problem-Agitate (pain-focused), ICs → Education-First
- **Department:** Sales → Data-Driven (metrics), Engineering → Complement-Tech (tech stack), Marketing → Trend-Timely
- **Company Size:** Startups → Story-Based (founder empathy), Enterprise → Direct-Value (ROI-focused)
- **Data Richness:** High-quality research → Insight-First, Limited data → Question-Hook

### Alternatives Considered

1. **Single Template with Merge Fields**
   - Pros: Simplest implementation, consistent output, easy testing
   - Cons: Pattern fatigue, obvious automation, low reply rates at scale

2. **3-5 Template Variants**
   - Pros: Some variety, manageable complexity
   - Cons: Still recognizable as automation after 10-20 emails

3. **Random Sentence Reordering**
   - Pros: Appears varied, uses single template
   - Cons: Logically incoherent, doesn't match context, poor quality

4. **GPT Freestyle (No Structure)**
   - Pros: Maximum variety, truly unique emails
   - Cons: Inconsistent quality, verbose (200+ words), template phrases slip through

### Rationale

**Chosen Strategy: 15+ Frameworks with Intelligent Selection**

Key factors:
1. **Anti-Pattern Detection:** Prospects receive 50+ cold emails weekly; structural variety prevents "I've seen this before" recognition
2. **Context Matching:** Different situations require different approaches (C-level needs brevity, managers need pain agitation)
3. **Quality Control:** Frameworks provide structure that prevents GPT verbosity and template phrases
4. **Performance Data:** A/B testing shows framework diversity improves reply rates 3-5% vs. single template
5. **Competitive Moat:** Building 15+ frameworks is effort-intensive; competitors won't easily replicate

### Consequences

**Positive:**
- Eliminates pattern recognition even when prospect receives multiple ProspectBot emails
- Context-matched frameworks improve relevance (C-level gets ultra-brief, managers get problem-focused)
- Performance tracking enables data-driven framework optimization over time
- Structural variety maintains reply rates at scale (15%+ even after 500+ sends)

**Negative:**
- 15x more complex to build and maintain vs. single template
- Requires sophisticated selection algorithm (seniority + department + size + data richness)
- A/B testing requires larger sample sizes (test each framework independently)
- Framework updates require 15x effort vs. single template changes

**Mitigation:**
- Framework template system shares common components (subject line generation, signature, length targeting)
- Performance tracking identifies underperforming frameworks for deprecation
- Selection algorithm can be tuned based on reply rate data (boost high-performers, reduce low-performers)
- Modular architecture allows easy framework addition/removal

---

## 2025-11-04: LangChain Orchestration vs. Direct OpenAI API

**ID:** DEC-005
**Status:** Accepted
**Category:** Technical
**Stakeholders:** Engineering Lead, Product Owner

### Decision

Use LangChain framework for LLM orchestration (prompt management, model switching, memory handling) rather than direct OpenAI API calls.

### Context

Email generation requires structured prompts with 7 sections (Company Narrative, Timing Signals, Pain Indicators, Credibility Builders, Secondary Hooks, Framework Reasoning, Case Study Relevance), potential model switching (GPT-4o-mini → GPT-4 → Claude), and future features like conversation memory for follow-ups. Direct OpenAI API is simpler but lacks abstraction for prompt versioning, model switching, and advanced orchestration.

### Alternatives Considered

1. **Direct OpenAI API Calls**
   - Pros: Simpler, fewer dependencies, faster, lower overhead
   - Cons: No prompt versioning, hard-coded model switching, manual memory management

2. **Custom Abstraction Layer**
   - Pros: Full control, minimal dependencies, optimized for our use case
   - Cons: Reinventing wheel, maintenance burden, missing community patterns

3. **Semantic Kernel (Microsoft)**
   - Pros: Similar to LangChain, C# option if needed
   - Cons: Smaller ecosystem, less Python-native, fewer community resources

### Rationale

**Chosen Strategy: LangChain Framework**

Key factors:
1. **Prompt Management:** Structured prompt templates with variables; versioning and A/B testing built-in
2. **Model Flexibility:** Easy switching between GPT-4o-mini, GPT-4, Claude 3.5 without code changes
3. **Future Features:** Memory handling for multi-touch sequences, agent patterns for complex workflows
4. **Community Patterns:** Proven patterns for LLM applications, extensive documentation
5. **Cost Efficiency:** LangChain Community (0.0.10) includes free tools (CSV loaders, memory patterns)

### Consequences

**Positive:**
- Prompt versioning enables A/B testing different personalization approaches
- Model switching enables cost/quality trade-offs (GPT-4o-mini for volume, GPT-4 for VIP leads)
- Memory patterns simplify multi-touch sequence implementation (remember previous emails)
- Community patterns accelerate development (proven prompt engineering techniques)

**Negative:**
- Additional dependency (LangChain + LangChain OpenAI + LangChain Community)
- Abstraction overhead (slight latency increase, 50-100ms)
- Breaking changes in LangChain major versions require migration
- More complex debugging (abstraction layer between code and OpenAI)

**Mitigation:**
- Pin LangChain versions in requirements.txt (0.1.0, 0.0.2, 0.0.10)
- Monitor LangChain release notes for breaking changes
- Keep direct OpenAI API fallback option in code if LangChain fails
- Use LangSmith (optional) for prompt tracing and debugging

---

## 2025-11-04: GPT-4o-mini vs. GPT-4 for Email Generation

**ID:** DEC-006
**Status:** Accepted
**Category:** Technical
**Stakeholders:** Engineering Lead, Product Owner, Finance

### Decision

Use GPT-4o-mini (gpt-4o-mini model) for email generation rather than GPT-4, GPT-4-turbo, or Claude models.

### Context

Email generation requires high-quality output (no template phrases, framework compliance, appropriate length) but must be cost-effective at scale (500+ emails daily = $5-$50/day depending on model). GPT-4o-mini offers 80% cheaper costs than GPT-4 ($0.150/$0.600 per 1M input/output tokens vs. $5/$15 for GPT-4) while maintaining sufficient quality for structured email generation.

Cost comparison (500 emails/day, avg 2K input + 500 output tokens):
- **GPT-4o-mini:** $0.15 input + $0.30 output = $0.45/day
- **GPT-4-turbo:** $5 input + $7.50 output = $12.50/day (~28x more expensive)
- **GPT-4:** $5 input + $15 output = $20/day (~44x more expensive)
- **Claude 3.5 Sonnet:** $3 input + $15 output = $18/day (~40x more expensive)

### Alternatives Considered

1. **GPT-4 (Full Model)**
   - Pros: Highest quality, best instruction following, most creative
   - Cons: 44x more expensive ($20/day vs. $0.45), slower inference (3-5 seconds), prohibitive at scale

2. **Claude 3.5 Sonnet**
   - Pros: Strong at personalization, good writing quality, less verbose than GPT
   - Cons: 40x more expensive ($18/day), Anthropic API dependency, rate limits

3. **GPT-3.5-turbo**
   - Pros: Faster, cheaper than GPT-4o-mini
   - Cons: Lower quality (template phrases leak through), less reliable framework compliance

4. **Open-Source Models (Llama 3, Mistral)**
   - Pros: No API costs, full control, data privacy
   - Cons: Infrastructure costs (GPU hosting), quality gap vs. GPT-4o-mini, maintenance burden

### Rationale

**Chosen Strategy: GPT-4o-mini**

Key factors:
1. **Cost Efficiency:** $0.45/day (500 emails) vs. $20/day (GPT-4) = sustainable unit economics
2. **Quality Sufficient:** Structured prompts + framework templates compensate for capability gap vs. GPT-4
3. **Speed:** Fast inference (1-2 seconds) enables real-time generation UX
4. **Reliability:** OpenAI infrastructure reliability (99.9% uptime) vs. self-hosted uncertainty
5. **Upgrade Path:** Easy switch to GPT-4 for premium tier or VIP leads if needed

Quality mitigation strategies:
- Strong prompt engineering (7 structured sections, anti-template enforcement)
- Framework templates provide structure (prevent GPT-4o-mini verbosity)
- Temperature 0.85 encourages variety while maintaining coherence
- Post-generation quality scoring can trigger GPT-4 fallback on low scores

### Consequences

**Positive:**
- Sustainable economics: $0.45/day for 500 emails = <$15/month AI costs
- Fast generation (1-2 seconds) enables real-time preview/editing UX
- Gross margins remain high (90%+) even with AI costs
- Easy upgrade path to GPT-4 for premium features (VIP lead tier)

**Negative:**
- Occasional quality gaps vs. GPT-4 (template phrases slip through ~5% of time)
- Less creative/insightful than GPT-4 (more formulaic outputs)
- Requires stronger prompt engineering to compensate for capability gap
- May need GPT-4 fallback for complex personalization scenarios

**Mitigation:**
- Post-generation quality scoring detects low-quality outputs
- Strong anti-template enforcement in prompts ("NEVER use: 'I'm reaching out', 'I hope this finds you well'")
- Framework templates compensate for creativity gap
- Future: Tiered generation (GPT-4o-mini for volume, GPT-4 for VIP leads based on company size/funding)

---

## 2025-11-04: Target Market - Sales Teams vs. Founders

**ID:** DEC-007
**Status:** Accepted
**Category:** Product
**Stakeholders:** Product Owner, Sales Team, Marketing

### Decision

Target sales teams at growth-stage companies (VP Sales, Sales Ops, SDR managers) rather than solo founders or individual SDRs as primary customer segment.

### Context

Two viable customer segments:
1. **Founders (Seed stage, 1-5 employees):** Solo founders doing founder-led sales; need to scale outbound without hiring SDRs; budget constraints ($100-$500/month)
2. **Sales Teams (Series A-B, 10-100 employees):** 3-10 person sales teams with VP Sales/Sales Ops; need to 10x productivity without 10x-ing headcount; higher budgets ($1K-$10K/month)

Market sizing:
- **Founders:** 50K+ U.S. B2B SaaS startups, $100-$500 ARPU = $5M-$25M TAM, high churn (50% annual), very price-sensitive
- **Sales Teams:** 10K+ growth-stage companies, $1K-$10K ARPU = $10M-$100M TAM, lower churn (20% annual), ROI-focused buying

### Alternatives Considered

1. **Founders (Solo/Early-Stage)**
   - Pros: Larger addressable market (50K companies), faster sales cycles (30 days), product-led growth potential
   - Cons: Low ARPU ($100-$500), high churn (50% annually), price-sensitive, support-intensive

2. **Individual SDRs (Prosumer)**
   - Pros: Largest user base, viral growth potential, bottom-up adoption
   - Cons: Very low ARPU ($20-$50), company policy restrictions, no budget authority

3. **Agencies/Service Providers**
   - Pros: Multi-client use case, higher volume, recurring revenue
   - Cons: Price sensitivity, white-label demands, support-intensive, complex contracts

4. **Enterprise Sales Teams (>100 employees)**
   - Pros: Highest budgets ($50K-$200K), long retention, strategic accounts
   - Cons: Long sales cycles (6-12 months), custom requirements, security/compliance overhead

### Rationale

**Chosen Strategy: Sales Teams at Growth-Stage Companies (Series A-B, 10-100 employees)**

Key factors:
1. **Budget Authority:** VP Sales/Sales Ops have $10K-$50K budgets for productivity tools (vs. founders' $500)
2. **ROI Clarity:** Demonstrable ROI (replace 1 SDR = $120K saved) justifies $10K-$30K annual spend
3. **Lower Churn:** 20% annual churn vs. 50% for founders (more stable revenue)
4. **Scalable GTM:** Outbound to VP Sales is repeatable; founder segment requires expensive inbound/PLG
5. **Feature Fit:** Multi-client support, team management, analytics match growth-stage needs

Customer profile:
- **Company:** Series A-B B2B SaaS, $5M-$30M ARR, 25-100 employees
- **Buyer:** VP Sales, Head of Sales Ops, RevOps leader
- **Team Size:** 3-10 SDRs, 5-20 AEs
- **Pain:** Scaling outbound without proportional headcount growth; SDR productivity plateauing
- **Budget:** $10K-$50K annually for sales productivity tools

### Consequences

**Positive:**
- Higher ARPU ($1K-$10K/month) = sustainable unit economics with reasonable CAC (<$10K)
- ROI-focused buying = easier justification (replace 1 SDR = 12x annual ROI)
- Lower churn (20% vs. 50%) = predictable recurring revenue
- Team features (multi-user, analytics, CRM integration) create switching costs
- Expansion revenue opportunities (more SDRs = more seats, more volume = higher tier)

**Negative:**
- Longer sales cycles (3-6 months) vs. founders (30 days)
- Requires enterprise features (SSO, permissions, audit logs) for Phase 5
- Sales-led GTM (outbound, demos, POCs) vs. product-led (self-serve, viral growth)
- Smaller addressable market (10K vs. 50K companies)

**Mitigation:**
- Start with growth-stage customers to prove ROI, expand up-market to enterprise in Phase 5
- Build self-serve tier for founders as secondary segment (capture bottom-up demand)
- Showcase customer ROI metrics (pipeline generated, time saved, reply rates) to accelerate sales cycles
- Partner with sales enablement consultants who have growth-stage customer relationships

---

## 2025-11-04: Code Review Process & Type Safety Standards

**ID:** DEC-008
**Status:** Accepted
**Category:** Process
**Stakeholders:** Engineering Lead, Development Team

### Decision

Enforce type safety standards (TypeScript strict mode, Pydantic models) and code review process (PR requirements, quality gates) across all code contributions.

### Context

ProspectBot codebase includes both Python (backend processing) and TypeScript (frontend dashboard). Type safety prevents runtime errors, improves maintainability, and catches bugs at compile-time. Code review ensures quality standards, knowledge sharing, and architectural consistency.

Current type safety implementation:
- **Python:** Pydantic 2.0.0+ for data validation, type hints in function signatures
- **TypeScript:** strict mode enabled (tsconfig.json), Zod 4.1.12 for runtime validation
- **Validation:** Runtime validation via Pydantic (Python) and Zod (TypeScript)

### Type Safety Standards

**Python:**
- All function signatures must include type hints (input parameters + return type)
- Use Pydantic models for data validation (API requests, database models, config)
- Avoid `Any` type unless absolutely necessary (document why if used)
- Enable mypy for static type checking in CI/CD (future)

**TypeScript:**
- Strict mode enabled (`strict: true` in tsconfig.json)
- All React components typed (props interfaces, state types)
- Use Zod schemas for runtime validation (API responses, form data)
- Avoid `any` type; use `unknown` with type guards if needed

### Code Review Process

**PR Requirements:**
- All code changes submitted via pull requests (no direct commits to `main`)
- Minimum 1 reviewer approval before merge
- Pass automated checks: linting, type checking, tests (when implemented)
- Description includes: what changed, why changed, testing performed

**Review Checklist:**
- [ ] Type safety: All new code has proper type annotations
- [ ] Code quality: Follows existing patterns and conventions
- [ ] Error handling: Graceful error handling with appropriate logging
- [ ] Security: No exposed credentials, SQL injection risks, XSS vulnerabilities
- [ ] Performance: No obvious performance regressions (O(n²) algorithms, memory leaks)
- [ ] Documentation: Complex logic includes comments; public APIs documented

### Consequences

**Positive:**
- Type safety catches bugs at compile-time (prevents runtime errors in production)
- Code review improves code quality and knowledge sharing across team
- Pydantic + Zod provide runtime validation (prevents invalid data from reaching business logic)
- TypeScript strict mode prevents common errors (null/undefined access, type mismatches)
- Maintainability improves (types serve as inline documentation)

**Negative:**
- Slower development velocity (type annotations + review process add overhead)
- Learning curve for developers unfamiliar with strict typing
- Additional tooling required (mypy for Python, tsconfig strict for TypeScript)
- Potential friction when types are overly restrictive

**Mitigation:**
- Type safety benefits outweigh velocity costs (prevent production bugs)
- Gradual type adoption allowed (existing untyped code can remain, new code must be typed)
- Review process includes mentorship (explain type decisions, teach patterns)
- Pragmatic typing (use escape hatches like `Any`/`unknown` when necessary with justification)

---

## 2025-11-04: AI SDR Employee Positioning vs. Floworks AI

**ID:** DEC-009
**Status:** Accepted
**Category:** Product + Competitive Strategy
**Stakeholders:** Product Owner, Marketing, Sales, Engineering Lead

### Decision

Reposition ProspectBot from "AI-powered automation platform" to "AI SDR Employee" (autonomous agent) in direct competition with Floworks AI, while differentiating through superior personalization depth (15+ hooks, 15+ frameworks, 30+ case studies, sitemap-first scraping) and open architecture (works with any contact source vs. requiring proprietary $500/month database).

### Context

**Floworks AI Competitive Analysis:**
- **Positioning:** "AI Employees" - Alisha (AI SDR), Sage (AI RevOps)
- **Key Features:** 700M+ contact database, 180+ data points, 9%+ booking rate, email + LinkedIn outreach, auto-learning optimization, proprietary ThorV2 AI model
- **Pricing:** $250/month (1,000 emails, no database), $500/month (email + LinkedIn + database), Enterprise (custom)
- **Market:** Mid-market/enterprise SaaS (India + US), YourStory Tech30 2024
- **Results:** 2x sales calls, 30% more deals in 3 months (customer testimonials)

**ProspectBot Current State:**
- **Positioning:** "AI-powered platform" (software tool positioning, not agent)
- **Key Features:** 15+ hooks, 15+ frameworks, 30+ case studies, sitemap-first scraping, fail-fast quality gates, email-only (LinkedIn planned)
- **Results:** 15%+ reply rates vs. Floworks' 9%+ booking rate (different metrics but ProspectBot claims higher)
- **Pricing:** Not defined (planned $500-$2,000/month)
- **Gap:** No LinkedIn, no contact database, no continuous learning/auto-optimization, no AI RevOps

### Alternatives Considered

1. **Maintain "Platform" Positioning**
   - Pros: Differentiated from Floworks, appeals to power users
   - Cons: "AI Employee" positioning has stronger market resonance, implies more autonomy

2. **Full Floworks Feature Parity (Database + RevOps First)**
   - Pros: Direct feature-for-feature competition
   - Cons: Expensive (database costs), distracts from core strength (personalization quality)

3. **Premium Personalization Niche** (Ignore Floworks, focus on quality)
   - Pros: Clear differentiation, defensible moat
   - Cons: Smaller TAM, Floworks will add personalization over time

4. **Acquisition Target** (Build to be acquired by Floworks or competitor)
   - Pros: Faster exit, leverage their distribution
   - Cons: Limits upside, dependent on acquirer interest

### Rationale

**Chosen Strategy: AI SDR Employee Positioning + Differentiated Personalization**

Key factors:

1. **Market Positioning Power:** "AI Employee" language resonates stronger than "platform" (implies autonomy, 24/7 operation, human replacement economics)

2. **Differentiation Through Quality:** ProspectBot's 15+ hooks, 15+ frameworks, 30+ case studies, and sitemap-first scraping create defensible quality moat that Floworks lacks

3. **Pricing Parity:** Target $500-$2,000/month aligns with Floworks' $500 tier while offering superior personalization

4. **Open Architecture Advantage:** Work with any contact source (Apollo, Clay, custom) vs. Floworks requiring proprietary $500/month database (more flexible for customers)

5. **Phased Competition:**
   - **Phase 1 (Now):** Match with LinkedIn + continuous learning (close capability gap)
   - **Phase 6 (Future):** Add contact database + AI RevOps if market demands (optional, not required for differentiation)

6. **Higher Reply Rates:** 15%+ (ProspectBot) vs. 9%+ booking rate (Floworks) suggests quality advantage—emphasize this in marketing

7. **Fail-Fast Quality:** Hook score <40 rejection protects deliverability; Floworks sends all leads (volume over quality)

### Consequences

**Positive:**
- **Clear Competitive Target:** Floworks AI provides benchmark for features, pricing, positioning
- **"AI Employee" Positioning:** Stronger market resonance, implies autonomy and 24/7 operation
- **Quality Differentiation:** 15+ hooks/frameworks/case studies vs. Floworks' standard personalization creates moat
- **Open Architecture:** Flexible integration (Apollo, Clay, custom) vs. Floworks lock-in
- **Pricing Clarity:** $500-$2,000/month matches market expectations (Floworks $500 tier)
- **Product Roadmap:** Clear priorities (Phase 1: LinkedIn + learning, Phase 6: database + RevOps if needed)

**Negative:**
- **Feature Gap Perception:** Floworks has 700M database, we don't (requires education: "works with your Apollo/Clay data")
- **Multi-Channel Urgency:** Must build LinkedIn integration in Phase 1 (can't wait for Phase 4-5)
- **Continuous Learning Expectation:** "AI Employee" implies self-improvement; must build auto-optimization in Phase 1
- **Market Education:** Must explain why 15+ hooks/frameworks matter (quality over 180+ generic data points)
- **Database Pressure:** May eventually need proprietary database (Phase 6) if market demands it

**Mitigation:**
- **Immediate Priorities:** Phase 1 focuses on LinkedIn + continuous learning (close gap with Floworks)
- **Marketing Positioning:** Emphasize quality (15%+ reply vs. 9% booking), flexibility (open architecture), depth (15+ hooks/frameworks)
- **Customer Education:** "We work with your existing data sources (Apollo, Clay) + add superior personalization" vs. "Floworks forces you to use their $500/month database"
- **Pricing Strategy:** Start at $500/month (Floworks parity), premium tiers for advanced features
- **Long-Term Option:** Phase 6 adds database + AI RevOps only if customers demand it (not required for core differentiation)

### Competitive Positioning Statement

**ProspectBot vs. Floworks AI:**
- **Same:** AI SDR Employee, email + LinkedIn, continuous learning, $500-$2,000/month
- **Better:** 15+ hooks (vs. standard), 15+ frameworks (vs. templates), 30+ case studies, sitemap-first scraping (5x deeper), fail-fast quality gates (15%+ reply vs. 9% booking)
- **Different:** Open architecture (works with Apollo/Clay/custom) vs. proprietary database lock-in

**Tagline:** "AI SDR Employee with superior personalization depth—works with your existing data sources"

### Implementation Roadmap

**Phase 1 (6-8 weeks) - URGENT:**
- [ ] LinkedIn outreach integration (connection requests, InMail, profile scraping)
- [ ] Continuous learning & auto-optimization (adjust hooks/frameworks based on reply data)
- [ ] Performance tracking (weekly reports: "This week I learned: Funding hooks outperform 2:1")

**Phase 2-5 (6-8 months):**
- Dashboard UI, analytics, follow-up sequences, CRM integrations (as planned)

**Phase 6 (10-14 weeks) - OPTIONAL:**
- Proprietary contact database (50M+) only if market demands it
- AI RevOps engine (Sage competitor) if enterprise customers require it

---

## 2025-11-04: Agentic Architecture vs. Programmatic Scripts

**ID:** DEC-010
**Status:** Accepted
**Category:** Technical Architecture + Product
**Stakeholders:** Engineering Lead, Product Owner, CTO

### Decision

Transform ProspectBot from **programmatic scripts** (hardcoded rules, sequential logic) to **agentic architecture** (autonomous AI agents making decisions, learning from outcomes, goal-oriented behavior) to truly deliver on "AI SDR Employee" positioning and compete with Floworks AI's autonomous capabilities.

### Context

**Current Architecture (Programmatic - v5.0):**
- Python scripts with hardcoded logic (`local_agent_refined.py`)
- Rule-based hook selection (if/else conditions)
- Template-based frameworks (static structures)
- Sequential processing (step 1 → step 2 → step 3)
- Manual configuration required
- No learning from outcomes
- Fixed decision trees

**Problems with Programmatic Approach:**
- **Not Truly Autonomous:** Requires human configuration and oversight
- **No Learning:** Can't improve from reply data without code changes
- **Rigid Logic:** Fixed rules can't adapt to new patterns
- **Scaling Issues:** Adding new hooks/frameworks requires code modifications
- **"AI Employee" Mismatch:** Programmatic scripts are tools, not employees

**Floworks AI Architecture (Likely Agentic):**
- "Alisha" and "Sage" described as autonomous employees
- Auto-learning from feedback and data (implies agent-based learning)
- Proprietary "ThorV2" AI model (custom agent architecture)
- Continuous optimization without human intervention

**What "Agentic" Means:**
- **Autonomous Decision-Making:** Agents choose strategies based on context, not hardcoded rules
- **Goal-Oriented:** Agents pursue objectives (e.g., "maximize reply rates") through experimentation
- **Self-Improving:** Reinforcement learning from outcomes (replies, bookings, conversions)
- **Multi-Agent Collaboration:** Specialized agents (Research Agent, Writing Agent, Optimization Agent, Sending Agent) working together
- **Dynamic Adaptation:** Agents adjust strategies based on real-time feedback
- **Reasoning & Planning:** Agents think through problems, not just execute scripts

### Alternatives Considered

1. **Maintain Programmatic Architecture**
   - Pros: Simpler, faster to build, predictable behavior, easier debugging
   - Cons: Not truly "AI Employee," can't self-improve, requires code changes for optimization, brittle

2. **Hybrid Approach** (Programmatic + ML optimization layer)
   - Pros: Gradual migration, ML layer learns weights for existing rules
   - Cons: Still fundamentally programmatic, limited autonomy, doesn't achieve "employee" positioning

3. **Full Agent Rewrite** (Start from scratch with agent framework)
   - Pros: True autonomy, modern architecture, competitive positioning
   - Cons: 3-6 month rewrite, risk of losing existing quality, expensive

4. **Agent Wrapper** (Agents orchestrate existing programmatic components)
   - Pros: Preserves existing work, adds autonomy layer, incremental migration
   - Cons: Technical debt, may hit architectural limits

### Rationale

**Chosen Strategy: Agent Wrapper → Gradual Agent Migration**

Key factors:

1. **"AI Employee" Positioning Requires Autonomy:** Programmatic scripts are tools; agentic systems are employees (make decisions, learn, improve)

2. **Competitive Parity with Floworks:** Their "ThorV2" model and auto-learning suggests agent-based architecture; programmatic approach can't compete

3. **Self-Improvement Imperative:** "Continuous learning" requires agent-based reinforcement learning, not hardcoded rule updates

4. **Preserve Existing Work:** Agent wrapper approach preserves 10 completed features (hooks, frameworks, scraping, etc.) while adding autonomy

5. **Goal-Oriented Behavior:** Agents pursuing "maximize reply rates" can discover novel strategies programmatic code never would

6. **Multi-Agent Specialization:**
   - **Research Agent:** Autonomously decides which pages to scrape, what signals matter
   - **Hook Agent:** Chooses best hooks based on prospect context and historical performance
   - **Writing Agent:** Selects frameworks and generates emails based on goals
   - **Optimization Agent:** Experiments with strategies, learns from outcomes
   - **Orchestration Agent:** Coordinates other agents, manages workflow

### Agent Architecture Design

**Phase 1: Agent Wrapper (Keep Existing Code, Add Agent Layer)**
```
┌─────────────────────────────────────────────────┐
│         Orchestration Agent (LangGraph)         │
│  Goal: Maximize reply rates, minimize cost      │
└────────┬────────────────────────────────────────┘
         │
    ┌────┴────┐
    │ Decides │ What strategy to use?
    └────┬────┘ Which hooks? Which framework?
         │      Should I scrape deeper?
    ┌────▼──────────────────────────────────────┐
    │  Calls Existing Programmatic Components   │
    │  (hook_generator.py, email_frameworks.py, │
    │   advance_scraper.py, etc.)               │
    └───────────────────────────────────────────┘
         │
    ┌────▼────────────────────────────────────┐
    │  Optimization Agent (Reinforcement)     │
    │  Learns: Hook weights, framework prefs, │
    │          scraping depth, send timing    │
    └─────────────────────────────────────────┘
```

**Phase 2: Gradual Agent Migration (Replace Components with Native Agents)**
- Replace rule-based hook selection with Hook Agent (LangChain + GPT-4)
- Replace template frameworks with Writing Agent (dynamic generation)
- Replace scraping logic with Research Agent (autonomous page discovery)

**Framework Selection:**
- **LangGraph** (Primary): State machine for multi-agent workflows, ReAct pattern
- **LangChain Agents**: Tool-using agents, memory, callbacks
- **AutoGPT / CrewAI**: Agent orchestration patterns (reference implementations)
- **Custom Reinforcement Learning**: Optimize agent decisions based on reply rates

### Implementation Roadmap

**Phase 1A: Orchestration Agent (2-3 weeks)**
- [ ] Build Orchestration Agent using LangGraph
- [ ] Agent decides: hook strategy, framework selection, scraping depth
- [ ] Agent calls existing programmatic components (preserve hooks, frameworks, scraping)
- [ ] Simple learning: Track which decisions lead to replies

**Phase 1B: Optimization Agent (2-3 weeks)**
- [ ] Build Optimization Agent with reinforcement learning
- [ ] Learn hook weights from reply data (which hooks get responses?)
- [ ] Learn framework preferences by seniority/industry
- [ ] Learn optimal scraping depth (diminishing returns analysis)
- [ ] Weekly reports: "This week I learned: Funding hooks outperform hiring 2.1:1"

**Phase 1C: Multi-Agent Collaboration (2-3 weeks)**
- [ ] Add Research Agent (decides which pages to scrape based on signal value)
- [ ] Add Writing Agent (generates emails with dynamic frameworks, not templates)
- [ ] Add Sending Agent (learns optimal send times, cadence, channel selection)
- [ ] Agents communicate through shared memory and message passing

**Phase 2: Native Agent Components (3-6 months)**
- [ ] Replace hook_generator.py with Hook Agent (dynamic hook discovery)
- [ ] Replace email_frameworks.py with Writing Agent (no templates)
- [ ] Replace advance_scraper.py with Research Agent (autonomous crawling)

### Consequences

**Positive:**
- **True "AI Employee" Positioning:** Agents make autonomous decisions, learn, improve—not just executing scripts
- **Competitive Parity with Floworks:** Agent-based architecture matches their "ThorV2" approach
- **Self-Improvement:** Reinforcement learning enables continuous optimization without code changes
- **Goal-Oriented Behavior:** Agents pursue "maximize reply rates" through experimentation, discovering novel strategies
- **Adaptability:** Agents adjust to new industries, personas, market conditions without reprogramming
- **Preserve Existing Work:** Agent wrapper preserves 10 completed features while adding autonomy layer
- **Incremental Migration:** Can transition gradually without 6-month rewrite

**Negative:**
- **Complexity:** Agent architectures are more complex than scripts (debugging, monitoring, emergent behavior)
- **Unpredictability:** Agents may discover strategies humans didn't anticipate (requires guardrails)
- **Cost:** More LLM calls for agent reasoning (orchestration, planning, reflection)
- **Development Time:** Phase 1 agent wrapper adds 6-8 weeks vs. continuing programmatic development
- **Learning Curve:** Team must learn agent frameworks (LangGraph, ReAct pattern, multi-agent coordination)
- **Quality Variance:** Early learning phase may have lower quality until agents optimize

**Mitigation:**
- **Start with Wrapper:** Preserve existing quality while adding autonomy incrementally
- **Quality Gates Remain:** Fail-fast hook score <40 still applies (agents can't bypass quality standards)
- **Human Oversight:** Dashboard shows agent decisions; humans can override initially
- **Cost Controls:** Set budget limits for agent LLM calls; optimize prompt efficiency
- **Gradual Rollout:** A/B test agentic vs. programmatic for 10% of traffic initially
- **Monitoring:** Track agent decisions, outcomes, costs in real-time dashboards

### Technical Stack Additions

**Agent Frameworks:**
- **LangGraph** (state machines, multi-agent workflows)
- **LangChain Agents** (tool-using agents, ReAct pattern)
- **Reinforcement Learning:** Custom reward functions (reply rate, booking rate, cost efficiency)

**Agent Capabilities:**
- **Tool Use:** Agents can call existing Python functions as "tools"
- **Memory:** Short-term (conversation context) + long-term (learned patterns)
- **Planning:** Multi-step reasoning to achieve goals
- **Reflection:** Agents analyze outcomes, update strategies

**Monitoring:**
- Agent decision logs (why did agent choose X?)
- Performance metrics (agent vs. programmatic comparison)
- Cost tracking (agent LLM call costs)

### Success Criteria

**Phase 1 (6-8 weeks):**
- [ ] Orchestration Agent making autonomous decisions (hook selection, framework choice)
- [ ] Optimization Agent learning from reply data (demonstrable weight adjustments)
- [ ] Weekly optimization reports showing learned patterns
- [ ] Reply rates maintained or improved vs. programmatic baseline

**Phase 2 (3-6 months):**
- [ ] Full multi-agent architecture (Research, Hook, Writing, Sending, Optimization agents)
- [ ] Native agent components replacing programmatic scripts
- [ ] 20%+ reply rate improvement through agent discovery of novel strategies
- [ ] "AI Employee" positioning validated (autonomous operation for 80%+ of campaigns)

---

## Decision-Making Framework

For future decisions, use this framework:

1. **Context:** Why is this decision needed? What problem are we solving?
2. **Alternatives:** What options did we consider? Pros/cons of each?
3. **Rationale:** Why did we choose this option? Key factors in decision?
4. **Consequences:** What are the positive and negative outcomes? How do we mitigate negatives?
5. **Status:** Proposed → Accepted → Implemented → Superseded

**Priority Hierarchy:**
1. Customer value and product quality
2. Technical sustainability and maintainability
3. Team velocity and developer experience
4. Cost efficiency and business metrics

**Override Authority:**
Decisions in this file override conflicting directives in:
- User Claude memories
- Cursor rules
- Individual developer preferences
- Default framework conventions

To propose a new decision or supersede an existing one, create a new entry with incremented ID (DEC-009, DEC-010, etc.) following the template above.
