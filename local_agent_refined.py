"""
Headless B2B Lead Generation Agent - REFINED VERSION
Apollo CSV-based personalization combined with web research.

== V3 Enhancements ==
- Apollo CSV integration with comprehensive data extraction
- extract_personalization_signals() for structured insight generation
- categorize_lead() for intelligent lead segmentation
- Enhanced GPT prompt combining Apollo structured data + web scraping
- Retry logic for robust email generation
- Skip leads without email addresses

== V4 Enhancements (Production-Ready) ==
- summarize_research(): LangChain-based research summarization to extract clean insights
- synthesize_personalization_summary(): 3-4 bullet point hook generation combining:
  * 1 key Apollo insight (funding, tech stack, company size)
  * 1 web event (launches, hiring, news)
  * 1 business constraint (small team, bootstrapped, scaling)
- Tone variation system: Auto-selects tone based on lead category
  * Executive → direct, concise, strategic
  * Marketing → friendly, collaborative, creative
  * Sales → consultative, solution-focused
  * Tech → technical, data-driven, logical
  * Operations → practical, process-oriented
- Deliverability best practices:
  * Subject lines under 55 characters
  * Plain text only (no links, images, HTML)
  * Spam word avoidance
  * Link detection and warnings
"""

import os
import asyncio
import json
import pandas as pd
import re
import random
from dotenv import load_dotenv
from supabase import create_client, Client
from langchain_community.document_loaders import WebBaseLoader
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains.summarize import load_summarize_chain
from langchain.schema import Document
from typing import Dict, List, Optional

# Configuration
CLIENT_ID_FOR_THIS_RUN = 1
CSV_FILE_PATH = "apollo-contacts-export (1).csv"
BATCH_SIZE = 5

# Rotation pools to add variation and reduce repetition

# Intro templates for dynamic opening lines
INTRO_TEMPLATES = [
    "Congrats on {context}",
    "Saw your recent update about {context}",
    "Loved seeing your {context} announcement",
    "Noticed {context} — impressive growth",
    "Just came across {context}",
    "Caught your news about {context}",
    "Following your progress with {context}",
    "Been tracking {context} — exciting stuff"
]

# Value propositions with benefit statements
VALUE_LINES = [
    "I handle the personalized research and outreach, so your team can focus on closing and strategy.",
    "I take care of prospect research, so your team stays focused on high-impact conversations.",
    "I build targeted outreach campaigns, so you only spend time on qualified leads.",
    "I manage the prospecting legwork, so your focus stays on revenue and growth."
]

# Proof statements from case study bank with specific metrics
PROOF_LINES = [
    "I helped a SaaS startup grow their reply rates by 3x through personalized outreach in just 8 weeks.",
    "Recently saved a 15-person tech company 10+ hours weekly by automating their prospecting workflow.",
    "Worked with a B2B team to shorten their sales cycle from 45 to 28 days through better targeting.",
    "Helped a bootstrapped startup book 12 qualified demos in their first month using this approach.",
    "Supported a scaling company to increase their meeting-booked rate from 8% to 22%.",
    "Assisted a growth-stage team to triple their outbound pipeline without hiring more SDRs."
]

# Call-to-action variations
CTAS = [
    "Would next week work for a quick chat?",
    "Worth a short intro call to explore this?",
    "Open to a 10-minute walkthrough next Tuesday or Thursday?",
    "Should I send over a one-pager or jump on a brief call?",
    "Want to compare notes on outreach automation this week?",
    "Free for a quick call to see if this could help?",
    "Worth exploring how this could work for your team?"
]

TONE_MAP = {
    "Executive": "executive and concise",
    "Marketing": "friendly and conversational",
    "Sales": "results-oriented and persuasive",
    "Tech": "analytical and to-the-point",
    "Operations": "practical and efficient",
    "General": "neutral and professional"
}


def build_research_hook(row: dict) -> str:
    """Generate a strong research hook from Apollo CSV fields."""
    company = str(row.get("company_name", "")).strip()
    funding = str(row.get("latest_funding", "")).strip()
    funding_amt = str(row.get("funding_amount", "")).strip()
    tech = str(row.get("technologies", "")).strip()
    industry = str(row.get("industry", "")).strip()
    employees = str(row.get("employees", "")).strip()
    city = str(row.get("city", "")).strip()

    # Priority: Funding > Tech > Industry > Size > Location
    if funding and funding.lower() not in ['', 'nan', 'none'] and funding_amt and funding_amt.lower() not in ['', 'nan', 'none']:
        return f"{company} recently raised {funding_amt} ({funding}) funding."
    elif tech and tech.lower() not in ['', 'nan', 'none']:
        first_tech = tech.split(',')[0].strip()
        return f"{company} is leveraging tools like {first_tech} to drive growth."
    elif industry and industry.lower() not in ['', 'nan', 'none']:
        return f"{company} operates in the {industry.lower()} space, focusing on innovation and scalability."
    elif employees and employees.lower() not in ['', 'nan', 'none']:
        try:
            emp_count = int(float(employees))
            return f"{company} is a growing team of about {emp_count} people."
        except (ValueError, TypeError):
            pass

    if city and city.lower() not in ['', 'nan', 'none']:
        return f"{company} is based in {city}, working on exciting developments."
    else:
        return f"Limited public data on {company} was found, but it appears to be in an active growth stage."


# ===================================================================
# SPRINT 1: DEEP RESEARCH LAYER - Intelligent Insight Extraction
# ===================================================================

def extract_deep_apollo_insights(lead: Dict) -> Dict:
    """
    Extract actionable insights from Apollo's 60+ columns with intelligent analysis.

    Returns a structured dict with:
    - funding_insights: Dict with funding stage, timing, and growth implications
    - growth_signals: Dict with company size, industry, and growth stage
    - contact_insights: Dict with decision authority and department focus
    - engagement_signals: Dict with email quality and technology signals
    - firmographic_context: Dict with location and revenue data
    - data_completeness_score: Int (0-100)
    - priority_insights: List of top 3 insights ranked by relevance
    """
    insights = {
        "funding_insights": {},
        "growth_signals": {},
        "contact_insights": {},
        "engagement_signals": {},
        "firmographic_context": {},
        "data_completeness_score": 0,
        "priority_insights": []
    }

    data_points = 0
    max_data_points = 20  # Track completeness

    # === A. FUNDING INTELLIGENCE ===
    funding = str(lead.get("latest_funding", "")).strip()
    funding_amt = str(lead.get("funding_amount", "")).strip()
    last_raised = str(lead.get("last_raised_at", "")).strip()
    total_funding = str(lead.get("total_funding", "")).strip()

    if funding and funding.lower() not in ['', 'nan', 'none', 'other', 'unknown', 'n/a']:
        data_points += 1
        # Only include valid funding stages (Seed, Series A, B, C, etc.)
        # Exclude generic/placeholder values like "Other", "Unknown"
        insights["funding_insights"]["stage"] = funding

        if funding_amt and funding_amt.lower() not in ['', 'nan', 'none']:
            data_points += 1
            formatted_amount = format_funding_amount(funding_amt)
            insights["funding_insights"]["latest_amount"] = formatted_amount

            # Generate timing insight (if we had last_raised_at)
            if last_raised and last_raised.lower() not in ['', 'nan', 'none']:
                data_points += 1
                insights["funding_insights"]["timing"] = "recent"
                insights["funding_insights"]["implication"] = "expansion mode"
            else:
                insights["funding_insights"]["implication"] = "growth phase"

        # Compare to total funding
        if total_funding and total_funding.lower() not in ['', 'nan', 'none']:
            data_points += 1
            insights["funding_insights"]["total"] = format_funding_amount(total_funding)
    else:
        # Bootstrapped signal
        insights["funding_insights"]["stage"] = "bootstrapped"
        insights["funding_insights"]["implication"] = "capital-efficient, high intent buyers"

    # === B. COMPANY GROWTH SIGNALS ===
    employees = str(lead.get("employees", "")).strip()
    industry = str(lead.get("industry", "")).strip()
    technologies = str(lead.get("technologies", "")).strip()

    if employees and employees.lower() not in ['', 'nan', 'none']:
        data_points += 1
        try:
            emp_count = int(float(employees))
            insights["growth_signals"]["team_size"] = emp_count

            # Segment by size
            if emp_count <= 10:
                insights["growth_signals"]["segment"] = "founder-led"
                insights["growth_signals"]["challenge"] = "wearing many hats"
            elif emp_count <= 50:
                insights["growth_signals"]["segment"] = "early team"
                insights["growth_signals"]["challenge"] = "high growth phase"
            elif emp_count <= 200:
                insights["growth_signals"]["segment"] = "scaling"
                insights["growth_signals"]["challenge"] = "process building"
            else:
                insights["growth_signals"]["segment"] = "enterprise"
                insights["growth_signals"]["challenge"] = "structured operations"
        except (ValueError, TypeError):
            pass

    if industry and industry.lower() not in ['', 'nan', 'none']:
        data_points += 1
        insights["growth_signals"]["industry"] = industry

        # Map to specific challenges (plural form for grammatical correctness)
        industry_lower = industry.lower()
        if "saas" in industry_lower or "software" in industry_lower:
            insights["growth_signals"]["industry_challenge"] = "CAC, churn, and expansion revenue"
        elif "fintech" in industry_lower or "financial" in industry_lower:
            insights["growth_signals"]["industry_challenge"] = "compliance, security, and trust"
        elif "health" in industry_lower or "medical" in industry_lower:
            insights["growth_signals"]["industry_challenge"] = "HIPAA compliance and provider adoption"
        elif "ecommerce" in industry_lower or "retail" in industry_lower:
            insights["growth_signals"]["industry_challenge"] = "customer acquisition costs"
        else:
            insights["growth_signals"]["industry_challenge"] = "market differentiation"

    # Technologies - use as proxy signals (don't mention directly)
    if technologies and technologies.lower() not in ['', 'nan', 'none']:
        data_points += 1
        tech_list = [t.strip().lower() for t in technologies.split(',')[:5]]
        insights["growth_signals"]["tech_stack"] = tech_list

        # Infer growth strategy from tech stack
        if "salesforce" in str(tech_list):
            insights["growth_signals"]["tech_signal"] = "serious about sales ops"
        elif "hubspot" in str(tech_list):
            insights["growth_signals"]["tech_signal"] = "marketing-led growth"
        elif "intercom" in str(tech_list):
            insights["growth_signals"]["tech_signal"] = "product-led growth"
        elif "segment" in str(tech_list):
            insights["growth_signals"]["tech_signal"] = "data-driven decisions"

    # === C. CONTACT INTELLIGENCE ===
    seniority = str(lead.get("seniority", "")).strip()
    title = str(lead.get("role", "")).strip()
    departments = str(lead.get("departments", "")).strip()

    if seniority and seniority.lower() not in ['', 'nan', 'none']:
        data_points += 1
        insights["contact_insights"]["seniority"] = seniority

        # Determine decision authority
        seniority_lower = seniority.lower()
        if any(level in seniority_lower for level in ['c-level', 'ceo', 'cfo', 'coo', 'cto', 'chief']):
            insights["contact_insights"]["authority"] = "strategic decision maker"
            insights["contact_insights"]["focus"] = "outcomes and ROI"
        elif any(level in seniority_lower for level in ['vp', 'vice president', 'director']):
            insights["contact_insights"]["authority"] = "tactical decision maker"
            insights["contact_insights"]["focus"] = "efficiency and results"
        elif "manager" in seniority_lower:
            insights["contact_insights"]["authority"] = "operational influencer"
            insights["contact_insights"]["focus"] = "execution and processes"

    if departments and departments.lower() not in ['', 'nan', 'none']:
        data_points += 1
        dept_lower = departments.lower()
        insights["contact_insights"]["department"] = departments

        # Understand their world
        if "sales" in dept_lower:
            insights["contact_insights"]["pain_points"] = "quota pressure, pipeline, conversion"
        elif "marketing" in dept_lower:
            insights["contact_insights"]["pain_points"] = "lead quality, attribution, ROI"
        elif "operations" in dept_lower or "ops" in dept_lower:
            insights["contact_insights"]["pain_points"] = "efficiency, cost reduction"
        elif "product" in dept_lower:
            insights["contact_insights"]["pain_points"] = "user adoption, retention"

    # === D. ENGAGEMENT SIGNALS ===
    email_status = str(lead.get("email_status", "")).strip()

    if email_status and email_status.lower() not in ['', 'nan', 'none']:
        data_points += 1
        insights["engagement_signals"]["email_status"] = email_status

        if "verified" in email_status.lower():
            insights["engagement_signals"]["email_quality"] = "high"
        else:
            insights["engagement_signals"]["email_quality"] = "standard"

    # === E. FIRMOGRAPHIC CONTEXT ===
    city = str(lead.get("city", "")).strip()
    state = str(lead.get("state", "")).strip()
    country = str(lead.get("country", "")).strip()
    revenue = str(lead.get("annual_revenue", "")).strip()

    if city and city.lower() not in ['', 'nan', 'none']:
        data_points += 1
        location = city
        if state and state.lower() not in ['', 'nan', 'none']:
            data_points += 1
            location += f", {state}"
        if country and country.lower() not in ['', 'nan', 'none', 'us', 'usa', 'united states']:
            location += f", {country}"
        insights["firmographic_context"]["location"] = location

    if revenue and revenue.lower() not in ['', 'nan', 'none']:
        data_points += 1
        insights["firmographic_context"]["revenue"] = revenue

    # === CALCULATE DATA COMPLETENESS SCORE ===
    insights["data_completeness_score"] = int((data_points / max_data_points) * 100)

    # === PRIORITIZE INSIGHTS (Top 3) ===
    priority_list = []

    # Priority 1: Funding insights (highest signal)
    if insights["funding_insights"].get("latest_amount"):
        priority_list.append({
            "type": "funding",
            "text": f"Raised {insights['funding_insights']['latest_amount']} {insights['funding_insights']['stage']}",
            "implication": insights["funding_insights"].get("implication", ""),
            "score": 100
        })

    # Priority 2: Industry + challenge
    if insights["growth_signals"].get("industry_challenge"):
        priority_list.append({
            "type": "industry",
            "text": f"{insights['growth_signals'].get('industry', 'Company')} facing {insights['growth_signals']['industry_challenge']}",
            "implication": "specific pain point to address",
            "score": 85
        })

    # Priority 3: Team size + segment
    if insights["growth_signals"].get("segment"):
        priority_list.append({
            "type": "team",
            "text": f"{insights['growth_signals'].get('team_size', 'Team')} employees - {insights['growth_signals']['segment']} stage",
            "implication": insights["growth_signals"].get("challenge", ""),
            "score": 70
        })

    # Priority 4: Contact authority
    if insights["contact_insights"].get("authority"):
        priority_list.append({
            "type": "contact",
            "text": f"{insights['contact_insights']['authority']} focused on {insights['contact_insights'].get('focus', 'results')}",
            "implication": insights["contact_insights"].get("pain_points", ""),
            "score": 60
        })

    # Sort by score and take top 3
    priority_list.sort(key=lambda x: x["score"], reverse=True)
    insights["priority_insights"] = priority_list[:3]

    return insights


def format_funding_amount(amount_str: str) -> str:
    """
    Format funding amounts into readable strings.
    Examples:
    - 1600000 → $1.6M
    - 2500000 → $2.5M
    - 700000 → $700K
    - 50000 → $50K
    - 3000000 → $3M
    """
    try:
        # Remove any non-numeric characters except decimal point
        clean_amount = ''.join(c for c in str(amount_str) if c.isdigit() or c == '.')

        if not clean_amount or clean_amount == '.':
            return str(amount_str)

        amount = float(clean_amount)

        if amount >= 1_000_000:
            # Format as millions
            millions = amount / 1_000_000
            if millions >= 100:
                return f"${int(millions)}M"
            elif millions == int(millions):
                return f"${int(millions)}M"
            else:
                formatted = f"${millions:.1f}M"
                # Remove trailing .0
                return formatted.replace('.0M', 'M')
        elif amount >= 1_000:
            # Format as thousands
            thousands = amount / 1_000
            if thousands == int(thousands):
                return f"${int(thousands)}K"
            else:
                return f"${int(thousands)}K"
        else:
            return f"${int(amount)}"
    except (ValueError, TypeError):
        # If parsing fails, return the original string
        return str(amount_str)


# ===================================================================
# SPRINT 2: INTELLIGENT HOOK GENERATION - Context-Aware Hooks
# ===================================================================

def build_intelligent_hook(apollo_insights: Dict, web_insights: Dict, lead: Dict) -> Dict:
    """
    Build an intelligent hook using 3-tier priority system.

    Returns a dict with:
    - hook_text: The actual hook text to use
    - hook_type: Type of hook (funding, product_launch, industry, team, fallback)
    - hook_score: Confidence score 0-100
    - tier: Which tier (1, 2, or 3)
    - context_data: Supporting data for the hook
    """
    hooks = []

    company_name = str(lead.get("company_name", "the company")).strip()

    # === TIER 1 HOOKS (Score: 80-100) - Use if available ===

    # 1.1 Specific funding round + clear growth signal
    funding_insights = apollo_insights.get("funding_insights", {})
    if funding_insights.get("latest_amount") and funding_insights.get("stage"):
        amount = funding_insights["latest_amount"]
        stage = funding_insights["stage"]
        implication = funding_insights.get("implication", "expansion mode")

        hooks.append({
            "hook_text": f"Congrats on the {amount} {stage} raise. With fresh capital, {implication} is likely a priority.",
            "hook_type": "funding_with_implication",
            "hook_score": 95,
            "tier": 1,
            "context_data": {"amount": amount, "stage": stage, "implication": implication}
        })

    # 1.2 Recent product launch + market timing
    if web_insights.get("product_updates"):
        product_update = web_insights["product_updates"][0]  # Most recent

        hooks.append({
            "hook_text": f"Saw {company_name} launched {product_update}. Getting in front of the right buyers quickly matters with new offerings.",
            "hook_type": "product_launch",
            "hook_score": 90,
            "tier": 1,
            "context_data": {"product": product_update}
        })

    # 1.3 Specific industry challenge + solution fit
    growth_signals = apollo_insights.get("growth_signals", {})
    if growth_signals.get("industry") and growth_signals.get("industry_challenge"):
        industry = growth_signals["industry"]
        challenge = growth_signals["industry_challenge"]

        # Use proper article (a/an) based on industry
        article = "an" if industry.lower()[0] in ['a', 'e', 'i', 'o', 'u'] else "a"

        hooks.append({
            "hook_text": f"As {article} {industry} company, {challenge} are always top of mind. Targeted outreach can help address these directly.",
            "hook_type": "industry_challenge",
            "hook_score": 85,
            "tier": 1,
            "context_data": {"industry": industry, "challenge": challenge}
        })

    # === TIER 2 HOOKS (Score: 60-79) - Use if Tier 1 unavailable ===

    # 2.1 Company size + growth stage insight
    if growth_signals.get("team_size") and growth_signals.get("segment"):
        team_size = growth_signals["team_size"]
        segment = growth_signals["segment"]
        challenge = growth_signals.get("challenge", "efficient growth")

        hooks.append({
            "hook_text": f"With a {team_size}-person team in the {segment} stage, {challenge} is crucial. Focused outreach can provide leverage.",
            "hook_type": "team_stage",
            "hook_score": 75,
            "tier": 2,
            "context_data": {"team_size": team_size, "segment": segment}
        })

    # 2.2 Technology stack + operational implication
    if growth_signals.get("tech_signal"):
        tech_signal = growth_signals["tech_signal"]

        hooks.append({
            "hook_text": f"I see you're {tech_signal}. Pairing that with targeted prospecting could unlock real efficiency gains.",
            "hook_type": "tech_stack",
            "hook_score": 70,
            "tier": 2,
            "context_data": {"tech_signal": tech_signal}
        })

    # 2.3 Recent hire/team expansion
    if web_insights.get("hiring_signals"):
        hiring_signal = web_insights["hiring_signals"][0]

        hooks.append({
            "hook_text": f"Noticed you're hiring for {hiring_signal}. Scaling the team means you'll need efficient outreach systems too.",
            "hook_type": "hiring",
            "hook_score": 72,
            "tier": 2,
            "context_data": {"role": hiring_signal}
        })

    # === TIER 3 HOOKS (Score: 40-59) - Fallback ===

    # 3.1 Industry-specific challenge (generic)
    if growth_signals.get("industry"):
        industry = growth_signals["industry"]

        hooks.append({
            "hook_text": f"Many {industry} companies struggle with finding the right buyers efficiently. Targeted outreach can help cut through the noise.",
            "hook_type": "industry_generic",
            "hook_score": 55,
            "tier": 3,
            "context_data": {"industry": industry}
        })

    # 3.2 Seniority-based pain point
    contact_insights = apollo_insights.get("contact_insights", {})
    if contact_insights.get("pain_points"):
        pain_points = contact_insights["pain_points"]

        hooks.append({
            "hook_text": f"In your role, {pain_points} are always competing priorities. Automating early-stage prospecting could free up bandwidth.",
            "hook_type": "role_pain",
            "hook_score": 50,
            "tier": 3,
            "context_data": {"pain_points": pain_points}
        })

    # 3.3 Generic but relevant observation
    if growth_signals.get("segment"):
        segment = growth_signals["segment"]

        hooks.append({
            "hook_text": f"Growing teams in the {segment} phase need leverage. Focused outreach can help you punch above your weight.",
            "hook_type": "growth_generic",
            "hook_score": 45,
            "tier": 3,
            "context_data": {"segment": segment}
        })

    # === SELECT HIGHEST SCORING HOOK ===
    if hooks:
        # Sort by score descending
        hooks.sort(key=lambda x: x["hook_score"], reverse=True)
        selected_hook = hooks[0]

        print(f"   🎯 Selected Hook: Tier {selected_hook['tier']} ({selected_hook['hook_type']}) - Score: {selected_hook['hook_score']}/100")

        return selected_hook
    else:
        # Ultimate fallback
        return {
            "hook_text": f"{company_name} appears to be in active growth mode. Efficient prospecting could unlock real gains.",
            "hook_type": "ultimate_fallback",
            "hook_score": 30,
            "tier": 3,
            "context_data": {}
        }


def generate_dynamic_opening(hook: Dict, lead: Dict) -> str:
    """
    Generate dynamic opening line using hook data.

    Formula: [Greeting + First Name] + [Specific Observation] + [Implication/Insight]

    Returns a natural, non-template opening (1-2 sentences).
    """
    first_name = str(lead.get("first_name", "")).strip()
    if not first_name or first_name.lower() in ['', 'nan', 'none']:
        first_name = "there"

    hook_text = hook.get("hook_text", "")
    hook_type = hook.get("hook_type", "")

    # Generate opening based on hook type
    if hook_type == "funding_with_implication":
        # Use hook directly - it already has good structure
        opening = f"{first_name}, {hook_text}"

    elif hook_type == "product_launch":
        opening = f"{first_name}, {hook_text}"

    elif hook_type == "industry_challenge":
        opening = f"{first_name}, {hook_text}"

    elif hook_type == "team_stage":
        opening = f"{first_name}, {hook_text}"

    elif hook_type == "hiring":
        opening = f"{first_name}, {hook_text}"

    else:
        # Generic format for tier 2/3 hooks
        opening = f"{first_name}, {hook_text}"

    return opening


def validate_email_quality(email_body: str, subject: str, lead: Dict) -> Dict:
    """
    Validate email quality and detect banned phrases.

    Returns a dict with:
    - quality_score: Int 0-10
    - passed: Boolean (True if score >= 7)
    - issues: List of detected issues
    - banned_phrases_found: List of banned phrases detected
    - suggestions: List of improvement suggestions
    """
    quality_score = 10  # Start with perfect score
    issues = []
    banned_phrases = []
    suggestions = []

    # === IMMEDIATE FAILURES (Score 0) ===
    immediate_failures = [
        "I handle the prospecting",
        "I take care of",
        "Following your progress with work with",
        "Limited company information available",
        "maximizing your stack's ROI"
    ]

    body_lower = email_body.lower()

    for phrase in immediate_failures:
        if phrase.lower() in body_lower:
            quality_score = 0
            banned_phrases.append(phrase)
            issues.append(f"BANNED PHRASE: '{phrase}'")
            suggestions.append(f"Remove '{phrase}' - sounds too generic and template-like")

    if quality_score == 0:
        return {
            "quality_score": 0,
            "passed": False,
            "issues": issues,
            "banned_phrases_found": banned_phrases,
            "suggestions": suggestions
        }

    # === WEAK PHRASES (Reduce score by 2 each) ===
    weak_phrases = [
        "probably", "might", "could",
        "growth", "scale", "leverage",
        "quick call", "brief chat", "intro call"
    ]

    for phrase in weak_phrases:
        if phrase in body_lower:
            quality_score -= 2
            issues.append(f"Weak phrase: '{phrase}'")
            suggestions.append(f"Replace '{phrase}' with more confident language")

    # === QUALITY CHECKS ===

    company_name = str(lead.get("company_name", "")).strip()
    first_name = str(lead.get("first_name", "")).strip()

    # Check 1: Company name appears 1-2 times
    if company_name:
        company_count = body_lower.count(company_name.lower())
        if company_count == 0:
            quality_score -= 1
            issues.append("Company name not mentioned")
            suggestions.append(f"Mention '{company_name}' 1-2 times for personalization")
        elif company_count > 2:
            quality_score -= 1
            issues.append(f"Company name used {company_count} times (too many)")
            suggestions.append("Reduce company name usage to 1-2 times")

    # Check 2: First name used naturally
    if first_name and first_name.lower() not in ['', 'nan', 'none', 'there']:
        if first_name.lower() not in body_lower:
            quality_score -= 1
            issues.append("First name not used")
            suggestions.append(f"Use '{first_name}' in opening")

    # Check 3: Specific number/metric mentioned
    has_number = any(char.isdigit() for char in email_body)
    if not has_number:
        quality_score -= 1
        issues.append("No specific metrics or numbers")
        suggestions.append("Add specific data points (team size, funding amount, etc.)")

    # Check 4: Word count 90-120
    word_count = len(email_body.split())
    if word_count < 90:
        quality_score -= 1
        issues.append(f"Too short ({word_count} words, aim for 90-120)")
        suggestions.append("Add more context or proof")
    elif word_count > 120:
        quality_score -= 1
        issues.append(f"Too long ({word_count} words, aim for 90-120)")
        suggestions.append("Trim unnecessary words for mobile-friendliness")

    # Check 5: Subject line length
    if len(subject) > 50:
        quality_score -= 1
        issues.append(f"Subject too long ({len(subject)} chars, max 50)")
        suggestions.append("Shorten subject line for better open rates")

    # === TECH STACK MENTIONS (should use as proxy, not mention directly) ===
    tech_mentions = ["salesforce", "hubspot", "intercom", "segment"]
    for tech in tech_mentions:
        if tech in body_lower:
            quality_score -= 1
            issues.append(f"Direct tech stack mention: {tech}")
            suggestions.append(f"Don't mention '{tech}' directly - use as signal for growth strategy instead")

    # Ensure score doesn't go below 0
    quality_score = max(0, quality_score)

    return {
        "quality_score": quality_score,
        "passed": quality_score >= 7,
        "issues": issues,
        "banned_phrases_found": banned_phrases,
        "suggestions": suggestions
    }


# ===================================================================
# SPRINT 3: VALUE PROPOSITION & CASE STUDY INTELLIGENCE
# ===================================================================

# Case Study Library - 15 diverse case studies with detailed metadata
CASE_STUDY_LIBRARY = [
    {
        "id": "cs_001",
        "client_type": "SaaS",
        "stage": "Seed",
        "team_size_range": (5, 15),
        "challenge": "Founder-led sales scaling",
        "solution": "Targeted account lists + founder-friendly messaging",
        "result_metric": "demos_booked",
        "result_value": 12,
        "result_timeframe": "first month",
        "result_detail": "qualified demos from 84 outreach sequences",
        "relevant_for": ["Seed SaaS", "Founder-led", "Small team", "Early stage"],
        "use_count": 0,
        "industry_match": ["saas", "software"]
    },
    {
        "id": "cs_002",
        "client_type": "FinTech",
        "stage": "Series A",
        "team_size_range": (20, 50),
        "challenge": "Complex buying committees",
        "solution": "Multi-threaded outreach to economic + technical buyers",
        "result_metric": "sales_cycle",
        "result_value": "reduced from 45 to 28 days",
        "result_timeframe": "8 weeks",
        "result_detail": "through better buyer mapping",
        "relevant_for": ["Series A", "B2B", "Complex sales", "FinTech"],
        "use_count": 0,
        "industry_match": ["fintech", "financial"]
    },
    {
        "id": "cs_003",
        "client_type": "HealthTech",
        "stage": "Series B",
        "team_size_range": (50, 200),
        "challenge": "Reaching decision makers in healthcare orgs",
        "solution": "HIPAA-compliant messaging with clinical validation focus",
        "result_metric": "qualified_meetings",
        "result_value": 23,
        "result_timeframe": "6 weeks",
        "result_detail": "with hospital CIOs and CMIOs",
        "relevant_for": ["Series B", "HealthTech", "Enterprise", "Healthcare"],
        "use_count": 0,
        "industry_match": ["health", "medical", "healthcare"]
    },
    {
        "id": "cs_004",
        "client_type": "eCommerce",
        "stage": "Bootstrapped",
        "team_size_range": (3, 10),
        "challenge": "Capital-efficient customer acquisition",
        "solution": "High-intent buyer targeting with conversion-focused messaging",
        "result_metric": "conversion_rate",
        "result_value": "18% demo-to-close",
        "result_timeframe": "3 months",
        "result_detail": "vs 6% industry average",
        "relevant_for": ["Bootstrapped", "eCommerce", "Small team", "High ROI focus"],
        "use_count": 0,
        "industry_match": ["ecommerce", "retail"]
    },
    {
        "id": "cs_005",
        "client_type": "B2B SaaS",
        "stage": "Series A",
        "team_size_range": (15, 30),
        "challenge": "Building repeatable sales motion",
        "solution": "ICP testing across 200+ accounts before SDR hiring",
        "result_metric": "messaging_validation",
        "result_value": "3 winning templates",
        "result_timeframe": "4 weeks",
        "result_detail": "from A/B testing 12 variations",
        "relevant_for": ["Series A", "SaaS", "Pre-SDR", "Sales ops"],
        "use_count": 0,
        "industry_match": ["saas", "software"]
    },
    {
        "id": "cs_006",
        "client_type": "DevTools",
        "stage": "Seed",
        "team_size_range": (5, 12),
        "challenge": "Reaching technical decision makers",
        "solution": "Technical depth in messaging + GitHub/Stack Overflow targeting",
        "result_metric": "reply_rate",
        "result_value": "31%",
        "result_timeframe": "first campaign",
        "result_detail": "from developer advocates and engineering leads",
        "relevant_for": ["Seed", "DevTools", "Technical audience", "Developer-focused"],
        "use_count": 0,
        "industry_match": ["software", "developer tools", "saas"]
    },
    {
        "id": "cs_007",
        "client_type": "MarTech",
        "stage": "Series A",
        "team_size_range": (20, 40),
        "challenge": "Competing with established players",
        "solution": "Differentiation messaging focused on unique positioning",
        "result_metric": "pipeline_growth",
        "result_value": "2.3x increase",
        "result_timeframe": "Q1",
        "result_detail": "by targeting dissatisfied competitor customers",
        "relevant_for": ["Series A", "Competitive market", "MarTech", "Differentiation"],
        "use_count": 0,
        "industry_match": ["marketing", "saas"]
    },
    {
        "id": "cs_008",
        "client_type": "AI/ML Platform",
        "stage": "Series B",
        "team_size_range": (40, 80),
        "challenge": "Educating market on new technology",
        "solution": "Educational content + use case focused outreach",
        "result_metric": "qualified_pipeline",
        "result_value": "$1.2M",
        "result_timeframe": "10 weeks",
        "result_detail": "with data science teams at mid-market companies",
        "relevant_for": ["Series B", "AI/ML", "Market education", "Technical"],
        "use_count": 0,
        "industry_match": ["ai", "machine learning", "software"]
    },
    {
        "id": "cs_009",
        "client_type": "Cybersecurity",
        "stage": "Series A",
        "team_size_range": (15, 35),
        "challenge": "Long enterprise sales cycles",
        "solution": "Multi-stakeholder engagement + compliance-focused messaging",
        "result_metric": "meeting_to_poc",
        "result_value": "43%",
        "result_timeframe": "8 weeks",
        "result_detail": "by involving security + IT + procurement early",
        "relevant_for": ["Series A", "Cybersecurity", "Enterprise", "Complex sales"],
        "use_count": 0,
        "industry_match": ["security", "cybersecurity", "software"]
    },
    {
        "id": "cs_010",
        "client_type": "HR Tech",
        "stage": "Bootstrapped",
        "team_size_range": (8, 20),
        "challenge": "Limited brand awareness",
        "solution": "Referral-focused outreach + social proof at scale",
        "result_metric": "referral_rate",
        "result_value": "37%",
        "result_timeframe": "5 weeks",
        "result_detail": "of booked meetings led to peer introductions",
        "relevant_for": ["Bootstrapped", "HR Tech", "Brand building", "Referrals"],
        "use_count": 0,
        "industry_match": ["hr", "human resources", "saas"]
    },
    {
        "id": "cs_011",
        "client_type": "Analytics Platform",
        "stage": "Series A",
        "team_size_range": (25, 50),
        "challenge": "Crowded market differentiation",
        "solution": "Vertical-specific campaigns targeting niche industries",
        "result_metric": "win_rate",
        "result_value": "52%",
        "result_timeframe": "Q2",
        "result_detail": "in retail vertical vs 18% in horizontal approach",
        "relevant_for": ["Series A", "Analytics", "Vertical focus", "Differentiation"],
        "use_count": 0,
        "industry_match": ["analytics", "data", "saas"]
    },
    {
        "id": "cs_012",
        "client_type": "Sales Enablement",
        "stage": "Seed",
        "team_size_range": (6, 15),
        "challenge": "Selling to sales leaders (meta problem)",
        "solution": "Results-focused messaging with clear ROI metrics",
        "result_metric": "demo_show_rate",
        "result_value": "84%",
        "result_timeframe": "first month",
        "result_detail": "by speaking their language of quota and pipeline",
        "relevant_for": ["Seed", "Sales tools", "Sales audience", "ROI-focused"],
        "use_count": 0,
        "industry_match": ["sales", "saas"]
    },
    {
        "id": "cs_013",
        "client_type": "API Platform",
        "stage": "Series A",
        "team_size_range": (18, 35),
        "challenge": "Developer adoption at enterprise",
        "solution": "Bottom-up + top-down dual approach messaging",
        "result_metric": "enterprise_deals",
        "result_value": 7,
        "result_timeframe": "12 weeks",
        "result_detail": "averaging $45K ARR each",
        "relevant_for": ["Series A", "API", "Developer + Enterprise", "Dual approach"],
        "use_count": 0,
        "industry_match": ["api", "developer tools", "saas"]
    },
    {
        "id": "cs_014",
        "client_type": "Customer Success Platform",
        "stage": "Series B",
        "team_size_range": (60, 120),
        "challenge": "Scaling outbound across multiple segments",
        "solution": "Segment-specific playbooks with A/B testing framework",
        "result_metric": "segments_launched",
        "result_value": 5,
        "result_timeframe": "16 weeks",
        "result_detail": "each with >15% reply rate",
        "relevant_for": ["Series B", "Customer Success", "Multi-segment", "Scaling"],
        "use_count": 0,
        "industry_match": ["customer success", "saas"]
    },
    {
        "id": "cs_015",
        "client_type": "Collaboration Tool",
        "stage": "Bootstrapped",
        "team_size_range": (4, 12),
        "challenge": "Competing against free alternatives",
        "solution": "Premium feature focus + power user targeting",
        "result_metric": "free_to_paid",
        "result_value": "23%",
        "result_timeframe": "8 weeks",
        "result_detail": "conversion rate from targeted outreach",
        "relevant_for": ["Bootstrapped", "Freemium", "Collaboration", "Conversion"],
        "use_count": 0,
        "industry_match": ["collaboration", "productivity", "saas"]
    }
]


def select_relevant_case_study(lead: Dict, apollo_insights: Dict) -> Dict:
    """
    Select the most relevant case study using intelligent matching algorithm.

    Returns a dict with:
    - case_study: The selected case study object
    - match_score: Score 0-100 indicating relevance
    - match_reasons: List of why this case study was selected
    """
    # Extract lead characteristics
    funding_stage = apollo_insights.get("funding_insights", {}).get("stage", "")
    team_size = apollo_insights.get("growth_signals", {}).get("team_size", 0)
    industry = apollo_insights.get("growth_signals", {}).get("industry", "").lower()
    segment = apollo_insights.get("growth_signals", {}).get("segment", "")

    best_match = None
    best_score = 0
    match_reasons = []

    for case_study in CASE_STUDY_LIBRARY:
        score = 0
        reasons = []

        # 1. Industry Match (+30 points)
        if industry:
            if any(ind in industry for ind in case_study["industry_match"]):
                score += 30
                reasons.append(f"Industry match: {case_study['client_type']}")
            elif any(keyword in industry for keyword in ["saas", "software"]) and \
                 any(keyword in str(case_study["industry_match"]) for keyword in ["saas", "software"]):
                score += 15
                reasons.append(f"Related industry: {case_study['client_type']}")

        # 2. Stage Match (+25 points)
        if funding_stage:
            if funding_stage.lower() == case_study["stage"].lower():
                score += 25
                reasons.append(f"Stage match: {case_study['stage']}")
            elif (funding_stage.lower() in ["seed", "series a"] and case_study["stage"] in ["Seed", "Series A"]) or \
                 (funding_stage.lower() in ["series a", "series b"] and case_study["stage"] in ["Series A", "Series B"]):
                score += 15
                reasons.append(f"Adjacent stage: {case_study['stage']}")
            elif funding_stage.lower() == "bootstrapped" and case_study["stage"] == "Bootstrapped":
                score += 25
                reasons.append("Bootstrapped match")

        # 3. Team Size Match (+20 points)
        if team_size:
            min_size, max_size = case_study["team_size_range"]
            if min_size <= team_size <= max_size:
                score += 20
                reasons.append(f"Team size match: {team_size} people")
            elif abs(team_size - min_size) <= 10 or abs(team_size - max_size) <= 10:
                score += 10
                reasons.append(f"Similar team size: {team_size} people")

        # 4. Segment/Challenge Match (+25 points)
        if segment:
            relevant_terms = " ".join(case_study["relevant_for"]).lower()
            if segment.lower() in relevant_terms:
                score += 25
                reasons.append(f"Segment match: {segment}")
            elif any(term in relevant_terms for term in [segment.lower(), "early", "scaling", "growth"]):
                score += 15
                reasons.append(f"Related segment: {case_study['challenge']}")

        # Track usage to avoid overuse (reduce score if used too many times)
        usage_penalty = min(case_study["use_count"] * 5, 20)
        score -= usage_penalty

        # Update best match
        if score > best_score and score >= 50:  # Minimum score threshold
            best_score = score
            best_match = case_study
            match_reasons = reasons

    if best_match:
        # Increment use count
        best_match["use_count"] += 1

        return {
            "case_study": best_match,
            "match_score": best_score,
            "match_reasons": match_reasons
        }
    else:
        # Return generic fallback if no good match
        return {
            "case_study": CASE_STUDY_LIBRARY[0],  # Use first as fallback
            "match_score": 40,
            "match_reasons": ["Generic fallback - no strong match found"]
        }


def format_case_study(case_study_match: Dict, lead: Dict) -> str:
    """
    Format case study into natural email-friendly text.

    Returns a 2-3 sentence case study description.
    """
    cs = case_study_match["case_study"]

    # Format result metric into natural language
    result_metric = cs['result_metric']
    result_value = cs['result_value']

    # Map metric keys to natural language
    metric_map = {
        "demos_booked": "qualified demos booked",
        "sales_cycle": "sales cycle",
        "qualified_meetings": "qualified meetings",
        "conversion_rate": "conversion rate",
        "messaging_validation": "winning messaging templates",
        "reply_rate": "reply rate",
        "pipeline_growth": "pipeline growth",
        "qualified_pipeline": "qualified pipeline",
        "meeting_to_poc": "meeting-to-POC rate",
        "referral_rate": "referral rate",
        "win_rate": "win rate",
        "demo_show_rate": "demo show rate",
        "enterprise_deals": "enterprise deals",
        "segments_launched": "market segments launched",
        "free_to_paid": "free-to-paid conversion"
    }

    metric_text = metric_map.get(result_metric, result_metric)

    # Build case study text with proper formatting
    if result_metric == "sales_cycle":
        # Special case for sales cycle
        case_study_text = (
            f"I worked with a {cs['stage']} {cs['client_type']} company—similar size and stage—"
            f"that was struggling with {cs['challenge']}. "
            f"We {cs['solution']}, which {result_value} "
            f"in {cs['result_timeframe']} {cs['result_detail']}."
        )
    else:
        # Standard format
        case_study_text = (
            f"I worked with a {cs['stage']} {cs['client_type']} company—similar size and stage—"
            f"that was struggling with {cs['challenge']}. "
            f"We {cs['solution']}, resulting in {result_value} {metric_text} "
            f"in {cs['result_timeframe']} {cs['result_detail']}."
        )

    return case_study_text


def customize_value_prop(lead_category: str, apollo_insights: Dict, hook: Dict) -> str:
    """
    Customize value proposition based on lead persona and context.

    Returns a personalized value prop (1-2 sentences).
    """
    # Extract context
    funding_stage = apollo_insights.get("funding_insights", {}).get("stage", "")
    segment = apollo_insights.get("growth_signals", {}).get("segment", "")
    department = apollo_insights.get("contact_insights", {}).get("department", "")
    authority = apollo_insights.get("contact_insights", {}).get("authority", "")

    # Persona-specific value props
    if lead_category == "Executive":
        if funding_stage.lower() in ["seed", "series a"]:
            return "I run targeted campaigns so you can focus on product development and fundraising while we test messaging and ICP fit."
        elif segment in ["founder-led", "early team"]:
            return "I handle early-stage prospecting so your team stays focused on closing and customer success."
        else:
            return "I build systematic outbound programs with clear metrics and ROI tracking for board reporting."

    elif lead_category == "Sales":
        if segment in ["founder-led", "early team"]:
            return "I test messaging and ICP across targeted campaigns before you scale your SDR team, saving hiring costs and ramp time."
        elif authority == "strategic decision maker":
            return "I build repeatable sales motions with A/B tested messaging so your team focuses on high-value conversations."
        else:
            return "I handle top-of-funnel prospecting so your AEs focus on demoing and closing qualified pipeline."

    elif lead_category == "Marketing":
        if department and "marketing" in department.lower():
            return "I build top-of-funnel programs that feed qualified conversations to your sales team with full attribution tracking."
        else:
            return "I create personalized campaigns that generate marketing-qualified leads with measurable conversion rates."

    elif lead_category == "Operations":
        return "I run systematic outbound programs with clear metrics, documented processes, and predictable ROI for efficient scaling."

    elif lead_category == "Tech":
        return "I automate prospecting workflows with data-driven targeting so engineering resources stay focused on product development."

    else:
        # Generic fallback
        if funding_stage.lower() == "bootstrapped":
            return "I focus on high-fit accounts where conversations actually convert—no spray and pray, just targeted efficiency."
        else:
            return "I handle the research and outreach legwork so your team focuses on what moves the needle."


class LeadGenerationAgent:
    """Main agent class for processing leads with Apollo data personalization."""

    def __init__(self):
        """Initialize the agent with necessary configurations and clients."""
        load_dotenv()

        # Initialize Supabase client
        self.supabase_url = os.getenv("SUPABASE_URL")
        self.supabase_key = os.getenv("SUPABASE_SERVICE_KEY")
        self.openai_api_key = os.getenv("OPENAI_API_KEY")

        if not all([self.supabase_url, self.supabase_key, self.openai_api_key]):
            raise ValueError("Missing required environment variables. Check your .env file.")

        self.supabase: Client = create_client(self.supabase_url, self.supabase_key)

        # Initialize OpenAI client for email generation (JSON mode)
        # Ultra-low temperature (0.1) to prevent creative rewrites and force exact copying
        self.llm = ChatOpenAI(
            model="gpt-4.1",
            temperature=0.1,  # Reduced from 0.7 to prevent LLM from rewriting provided components
            openai_api_key=self.openai_api_key,
            model_kwargs={"response_format": {"type": "json_object"}}
        )

        # Initialize separate LLM for research summarization (no JSON mode)
        self.summarization_llm = ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0.3,
            openai_api_key=self.openai_api_key
        )

        self.client_config = None

    def fetch_client_config(self, client_id: int) -> Dict:
        """Fetch client configuration from Supabase."""
        print(f"[CONFIG] Fetching client configuration for client_id={client_id}...")

        response = self.supabase.table("clients").select("*").eq("id", client_id).execute()

        if not response.data or len(response.data) == 0:
            raise ValueError(f"Client with ID {client_id} not found in database.")

        client = response.data[0]
        print(f"✅ Client found: {client.get('name', 'Unnamed Client')}")

        return client

    def extract_personalization_signals(self, row: Dict) -> str:
        """
        Extract personalization signals from Apollo CSV data.

        Returns a comma-separated summary string combining key insights:
        - Role/Seniority
        - Company size
        - Industry and Technologies
        - Funding stage and amount
        - Location
        """
        signals = []

        # Role and seniority
        role = str(row.get('Title', '')).strip()
        seniority = str(row.get('Seniority', '')).strip()
        if role and role.lower() not in ['', 'nan', 'none']:
            if seniority and seniority.lower() not in ['', 'nan', 'none']:
                signals.append(f"{seniority} {role}")
            else:
                signals.append(role)

        # Company context
        company = str(row.get('Company Name', '')).strip()
        if company and company.lower() not in ['', 'nan', 'none']:
            signals.append(f"at {company}")

        # Funding information
        latest_funding = str(row.get('Latest Funding', '')).strip()
        funding_amount = str(row.get('Latest Funding Amount', '')).strip()
        if latest_funding and latest_funding.lower() not in ['', 'nan', 'none']:
            if funding_amount and funding_amount.lower() not in ['', 'nan', 'none']:
                signals.append(f"recently raised {funding_amount} {latest_funding}")
            else:
                signals.append(f"in {latest_funding} stage")

        # Company size
        employees = str(row.get('# Employees', '')).strip()
        if employees and employees.lower() not in ['', 'nan', 'none']:
            try:
                emp_count = int(float(employees))
                if emp_count < 50:
                    signals.append(f"{emp_count}-person company")
                elif emp_count < 200:
                    signals.append(f"mid-size company ({emp_count} employees)")
                else:
                    signals.append(f"enterprise ({emp_count}+ employees)")
            except (ValueError, TypeError):
                pass

        # Industry
        industry = str(row.get('Industry', '')).strip()
        if industry and industry.lower() not in ['', 'nan', 'none']:
            signals.append(f"in {industry}")

        # Location
        city = str(row.get('Company City', '')).strip()
        country = str(row.get('Company Country', '')).strip()
        if city and city.lower() not in ['', 'nan', 'none']:
            location = city
            if country and country.lower() not in ['', 'nan', 'none', 'us', 'usa', 'united states']:
                location += f", {country}"
            signals.append(f"based in {location}")

        # Technologies
        technologies = str(row.get('Technologies', '')).strip()
        if technologies and technologies.lower() not in ['', 'nan', 'none']:
            tech_list = technologies.split(',')[:3]  # First 3 technologies
            tech_str = ', '.join([t.strip() for t in tech_list if t.strip()])
            if tech_str:
                signals.append(f"using {tech_str}")

        # Join all signals
        if signals:
            return ', '.join(signals) + '.'
        else:
            return "Limited company information available."

    def categorize_lead(self, row: Dict) -> str:
        """
        Categorize leads based on Department or Title fields.

        Returns one of: "Marketing", "Sales", "Tech", "Executive", "Operations", "General"
        """
        title = str(row.get('Title', '')).lower()
        department = str(row.get('Departments', '')).lower()
        seniority = str(row.get('Seniority', '')).lower()

        # Check department first
        if 'marketing' in department or 'marketing' in title:
            return "Marketing"
        elif 'sales' in department or 'sales' in title or 'revenue' in title:
            return "Sales"
        elif any(tech_term in department or tech_term in title for tech_term in
                 ['engineering', 'tech', 'developer', 'it', 'software', 'data', 'cto']):
            return "Tech"
        elif any(exec_term in title or exec_term in seniority for exec_term in
                 ['ceo', 'cfo', 'coo', 'founder', 'president', 'vp', 'chief', 'director']):
            return "Executive"
        elif any(ops_term in department or ops_term in title for ops_term in
                 ['operations', 'customer success', 'support', 'service']):
            return "Operations"
        else:
            return "General"

    def load_leads_from_csv(self, file_path: str) -> List[Dict]:
        """
        Load and process leads from Apollo CSV export with full enrichment data.
        """
        print(f"[CSV] Loading leads from {file_path}...")

        try:
            df = pd.read_csv(file_path)

            # Define all Apollo columns we want to capture
            apollo_columns = [
                "First Name", "Last Name", "Title", "Company Name",
                "Email", "Email Status", "Website",
                "Seniority", "Departments",
                "# Employees", "Industry", "Technologies",
                "Latest Funding", "Latest Funding Amount",
                "Company City", "Company State", "Company Country",
                "Person Linkedin Url", "Company Linkedin Url",
                "Annual Revenue"
            ]

            # Filter to available columns
            available_columns = [col for col in apollo_columns if col in df.columns]
            df_filtered = df[available_columns].copy()

            # Create full name
            if "First Name" in df_filtered.columns and "Last Name" in df_filtered.columns:
                df_filtered["name"] = (
                    df_filtered["First Name"].fillna("") + " " +
                    df_filtered["Last Name"].fillna("")
                ).str.strip()
            elif "First Name" in df_filtered.columns:
                df_filtered["name"] = df_filtered["First Name"]
            else:
                df_filtered["name"] = "Unknown"

            # Standardize column names
            column_mapping = {
                "Title": "role",
                "Company Name": "company_name",
                "Website": "company_website",
                "Email": "email",
                "Email Status": "email_status",
                "Seniority": "seniority",
                "Departments": "departments",
                "# Employees": "employees",
                "Industry": "industry",
                "Technologies": "technologies",
                "Latest Funding": "latest_funding",
                "Latest Funding Amount": "funding_amount",
                "Company City": "city",
                "Company State": "state",
                "Company Country": "country",
                "Person Linkedin Url": "linkedin_url",
                "Company Linkedin Url": "company_linkedin_url",
                "Annual Revenue": "annual_revenue",
                "First Name": "first_name",
                "Last Name": "last_name"
            }

            df_filtered = df_filtered.rename(columns=column_mapping)

            # Filter out rows without company name (critical field)
            df_filtered = df_filtered.dropna(subset=["company_name"])
            df_filtered = df_filtered[df_filtered["company_name"].str.strip() != ""]

            # Convert to dict records
            leads = df_filtered.to_dict("records")

            # Process each lead to add personalization signals and category
            for lead in leads:
                # Normalize empty values to empty string
                for key, value in lead.items():
                    if pd.isna(value) or value == "nan":
                        lead[key] = ""

                # Add personalization signals
                lead["personalization_summary"] = self.extract_personalization_signals(lead)
                lead["lead_category"] = self.categorize_lead(lead)

            print(f"✅ Loaded {len(leads)} leads from Apollo CSV")
            print(f"   Available enrichment fields: {len(available_columns)} columns")

            # Show sample personalization
            if leads:
                print(f"\n   Sample personalization:")
                print(f"   {leads[0]['name']}: {leads[0]['personalization_summary'][:100]}...")
                print(f"   Category: {leads[0]['lead_category']}")

            return leads

        except FileNotFoundError:
            print(f"❌ Error: CSV file not found at {file_path}")
            return []
        except KeyError as e:
            print(f"❌ Error: Expected column not found in CSV. Missing: {e}")
            if 'df' in locals():
                print(f"   Available columns: {df.columns.tolist()[:10]}...")
            return []
        except Exception as e:
            print(f"❌ Error loading CSV: {str(e)}")
            import traceback
            traceback.print_exc()
            return []

    # -----------------------------------------------------------------
    # WEB RESEARCH FUNCTIONS
    # -----------------------------------------------------------------
    async def research_lead(self, lead: Dict) -> str:
        """
        Research a lead by scraping their company website, prioritizing high-value pages.
        """
        company_website = lead.get("company_website", "").strip()
        if not company_website:
            return "No research data found."

        if not company_website.startswith(("http://", "https://")):
            company_website = "https://" + company_website

        # Prioritized list of pages to check
        pages_to_try = ["/about", "/blog", "/news", "/case-studies", "/"]

        all_research_text = ""

        for page in pages_to_try:
            url_to_scrape = company_website.rstrip('/') + page
            try:
                print(f"[RESEARCH] Scraping {url_to_scrape}...")

                loader = WebBaseLoader(url_to_scrape)
                loader.requests_kwargs = {'timeout': 5}

                docs = await asyncio.to_thread(loader.load)

                if docs and len(docs) > 0:
                    full_text = docs[0].page_content
                    cleaned_text = " ".join(full_text.split())

                    all_research_text += f"\n\n--- Content from {page} ---\n\n" + cleaned_text[:1000]

                    if len(all_research_text) > 2000:
                         print(f"✅ Research chunk found on {page}")
                         break
            except Exception as e:
                print(f"⚠️ Research failed for {url_to_scrape}: {str(e)}")

        if not all_research_text:
            return "No research data found."

        research_data = all_research_text[:3000]
        print(f"✅ Research completed: {len(research_data)} characters")
        return research_data

    async def research_linkedin(self, lead: Dict) -> str:
        """
        Research a lead's LinkedIn profile for high-value, timely data points.
        """
        linkedin_url = lead.get("linkedin_url", "").strip()
        if not linkedin_url:
            return ""

        try:
            print(f"[LINKEDIN] Researching LinkedIn profile...")

            loader = WebBaseLoader(linkedin_url)
            loader.requests_kwargs = {
                'timeout': 8,
                'headers': {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
            }

            docs = await asyncio.to_thread(loader.load)

            if docs and len(docs) > 0:
                full_text = docs[0].page_content
                cleaned_text = " ".join(full_text.split())

                linkedin_snippet = cleaned_text[:1500]

                print(f"✅ LinkedIn data found: {len(linkedin_snippet)} characters")
                return f"\n\n--- LinkedIn Profile Data ---\n\n{linkedin_snippet}"

        except Exception as e:
            print(f"⚠️ LinkedIn research failed: {str(e)[:100]}")
            return ""

        return ""

    async def analyze_web_research(self, research_data: str, lead: Dict) -> Dict:
        """
        Analyze web research data and extract structured insights using LangChain.

        Returns a dict with:
        - recent_blog_topics: List of recent blog post topics
        - product_updates: List of product/feature changes
        - hiring_signals: List of roles being hired
        - case_studies: List of customer stories/industries
        - company_mission: Company mission/values
        - recent_news: List of recent announcements
        - research_confidence: Score 0-100
        """
        if not research_data or research_data == "No research data found." or len(research_data) < 100:
            return {
                "recent_blog_topics": [],
                "product_updates": [],
                "hiring_signals": [],
                "case_studies": [],
                "company_mission": "",
                "recent_news": [],
                "research_confidence": 0
            }

        try:
            print(f"[WEB ANALYSIS] Extracting structured insights from research...")

            # Create extraction prompt
            extraction_prompt = f"""Analyze the following company website content and extract specific insights.

COMPANY WEBSITE CONTENT:
{research_data[:2000]}

Extract the following information (if available):
1. Recent blog posts or articles (last 30 days) - topics only
2. Product/feature updates or launches
3. Hiring signals (job openings, team expansion)
4. Case studies or customer stories (industries/company types)
5. Company mission statement or core values
6. Recent news or announcements

Return ONLY valid JSON:
{{
  "recent_blog_topics": ["topic1", "topic2"],
  "product_updates": ["update1", "update2"],
  "hiring_signals": ["role1", "role2"],
  "case_studies": ["industry1", "industry2"],
  "company_mission": "mission statement",
  "recent_news": ["news1", "news2"]
}}

If no information found for a category, use empty array [] or empty string "".
"""

            # Use extraction LLM with JSON mode
            extraction_llm = ChatOpenAI(
                model="gpt-4o-mini",
                temperature=0.2,
                openai_api_key=self.openai_api_key,
                model_kwargs={"response_format": {"type": "json_object"}}
            )

            response = await asyncio.to_thread(extraction_llm.invoke, extraction_prompt)

            # Parse JSON response
            extracted_data = json.loads(response.content)

            # Calculate research confidence score
            confidence = 0
            if extracted_data.get("recent_blog_topics"):
                confidence += 20
            if extracted_data.get("product_updates"):
                confidence += 25
            if extracted_data.get("hiring_signals"):
                confidence += 20
            if extracted_data.get("case_studies"):
                confidence += 15
            if extracted_data.get("company_mission"):
                confidence += 10
            if extracted_data.get("recent_news"):
                confidence += 10

            extracted_data["research_confidence"] = confidence

            print(f"✅ Web analysis complete: {confidence}% confidence")
            print(f"   Blog topics: {len(extracted_data.get('recent_blog_topics', []))}")
            print(f"   Product updates: {len(extracted_data.get('product_updates', []))}")
            print(f"   Hiring signals: {len(extracted_data.get('hiring_signals', []))}")

            return extracted_data

        except Exception as e:
            print(f"⚠️ Web analysis failed: {str(e)}")
            # Return empty structure on failure
            return {
                "recent_blog_topics": [],
                "product_updates": [],
                "hiring_signals": [],
                "case_studies": [],
                "company_mission": "",
                "recent_news": [],
                "research_confidence": 0
            }

    async def research_competitor_landscape(self, lead: Dict, apollo_insights: Dict) -> Dict:
        """
        Research competitor landscape based on industry and tech stack.

        Returns a dict with:
        - likely_competitors: List of 2-3 competitor names
        - differentiation_angle: Suggested positioning
        - competitive_insight: One-line insight for email
        """
        industry = apollo_insights.get("growth_signals", {}).get("industry", "")
        tech_stack = apollo_insights.get("growth_signals", {}).get("tech_stack", [])

        if not industry and not tech_stack:
            return {
                "likely_competitors": [],
                "differentiation_angle": "",
                "competitive_insight": ""
            }

        try:
            print(f"[COMPETITOR] Analyzing competitive landscape...")

            # Build competitor analysis prompt
            tech_str = ", ".join(tech_stack[:3]) if tech_stack else "not available"

            competitor_prompt = f"""Based on the following company information, identify likely competitors and suggest a differentiation angle.

COMPANY INFO:
- Industry: {industry}
- Tech Stack: {tech_str}

Provide:
1. 2-3 likely competitor names in this space
2. A differentiation angle for a B2B outreach service
3. A one-line competitive insight suitable for an email

Return ONLY valid JSON:
{{
  "likely_competitors": ["competitor1", "competitor2"],
  "differentiation_angle": "positioning statement",
  "competitive_insight": "one-line insight"
}}
"""

            # Use extraction LLM
            extraction_llm = ChatOpenAI(
                model="gpt-4o-mini",
                temperature=0.3,
                openai_api_key=self.openai_api_key,
                model_kwargs={"response_format": {"type": "json_object"}}
            )

            response = await asyncio.to_thread(extraction_llm.invoke, competitor_prompt)
            competitor_data = json.loads(response.content)

            print(f"✅ Competitor analysis complete")
            print(f"   Competitors: {', '.join(competitor_data.get('likely_competitors', []))}")

            return competitor_data

        except Exception as e:
            print(f"⚠️ Competitor analysis failed: {str(e)}")
            return {
                "likely_competitors": [],
                "differentiation_angle": "",
                "competitive_insight": ""
            }

    async def summarize_research(self, raw_text: str) -> str:
        """
        Summarize web research text to extract key insights and reduce noise.
        """
        if not raw_text or raw_text == "No research data found." or len(raw_text) < 300:
            return raw_text

        try:
            print(f"[RESEARCH SUMMARIZATION] Summarizing {len(raw_text)} characters...")

            # Create document
            docs = [Document(page_content=raw_text[:4000])]  # Limit to first 4000 chars

            # Create summarization chain with dedicated summarization LLM (no JSON mode)
            chain = load_summarize_chain(self.summarization_llm, chain_type="stuff")

            # Run summarization
            summary = await asyncio.to_thread(chain.run, docs)

            print(f"✅ Research summarized: {len(summary)} characters")
            return summary[:1000]

        except Exception as e:
            print(f"⚠️ Research summarization failed: {str(e)}")
            # Fallback to first 1000 chars if summarization fails
            return raw_text[:1000]

    def synthesize_personalization_summary(self, lead: Dict, research_data: str) -> str:
        """
        Synthesize a 3-4 bullet point summary combining Apollo + web research.

        Returns a structured summary with:
        - 1 key Apollo insight (funding, size, tech)
        - 1 web event or finding (if available)
        - 1 potential business constraint
        """
        bullets = []

        # Define all variables at the top to avoid scoping issues
        funding = str(lead.get('latest_funding', '')).strip()
        funding_amount = str(lead.get('funding_amount', '')).strip()
        tech = str(lead.get('technologies', '')).strip()
        employees = str(lead.get('employees', '')).strip()

        # 1. Key Apollo Insight
        apollo_insight = None

        # Priority: Funding > Tech Stack > Company Size
        if funding and funding.lower() not in ['', 'nan', 'none']:
            if funding_amount and funding_amount.lower() not in ['', 'nan', 'none']:
                apollo_insight = f"💰 Recently raised {funding_amount} in {funding}"
            else:
                apollo_insight = f"💰 Currently in {funding} stage"

        if not apollo_insight:
            if tech and tech.lower() not in ['', 'nan', 'none']:
                tech_list = tech.split(',')[:2]
                tech_str = ', '.join([t.strip() for t in tech_list if t.strip()])
                apollo_insight = f"🛠️ Using {tech_str} in their tech stack"

        if not apollo_insight:
            if employees and employees.lower() not in ['', 'nan', 'none']:
                try:
                    emp_count = int(float(employees))
                    if emp_count < 50:
                        apollo_insight = f"👥 Lean team of {emp_count} people"
                    elif emp_count < 200:
                        apollo_insight = f"👥 Mid-size company with {emp_count} employees"
                    else:
                        apollo_insight = f"👥 Enterprise with {emp_count}+ employees"
                except (ValueError, TypeError):
                    pass

        if apollo_insight:
            bullets.append(apollo_insight)

        # 2. Web Event (look for timely keywords)
        timely_keywords = [
            'launch', 'announce', 'release', 'expand', 'hire', 'hiring',
            'new', 'recent', 'upcoming', 'event', 'conference', 'raise',
            'funding', 'partnership', 'growth'
        ]

        web_event = None
        if research_data and research_data != "No research data found.":
            research_lower = research_data.lower()
            for keyword in timely_keywords:
                if keyword in research_lower:
                    # Extract sentence containing keyword
                    sentences = research_data.split('.')
                    for sentence in sentences:
                        if keyword in sentence.lower() and len(sentence) < 150:
                            web_event = f"📰 {sentence.strip()}"
                            break
                    if web_event:
                        break

        if web_event:
            bullets.append(web_event)

        # 3. Business Constraint (infer from Apollo data)
        constraint = None

        # Small team → limited bandwidth
        if employees and employees.lower() not in ['', 'nan', 'none']:
            try:
                emp_count = int(float(employees))
                if emp_count < 30:
                    constraint = f"⚡ Small team likely stretched thin between product and growth"
                elif 30 <= emp_count < 100:
                    constraint = f"⚡ Scaling phase - balancing growth with operational efficiency"
            except (ValueError, TypeError):
                pass

        # No funding → bootstrapped constraints
        if not constraint and (not funding or funding.lower() in ['', 'nan', 'none']):
            constraint = f"⚡ Bootstrapped operation - efficiency and ROI likely top priorities"

        # Tech stack complexity
        if not constraint and tech and tech.lower() not in ['', 'nan', 'none']:
            tech_count = len(tech.split(','))
            if tech_count > 5:
                constraint = f"⚡ Complex tech stack with {tech_count}+ tools - integration overhead"

        if constraint:
            bullets.append(constraint)

        # Build summary
        if bullets:
            return "\n".join(bullets)
        else:
            return "Limited actionable insights available."

    # -----------------------------------------------------------------
    # EMAIL GENERATION WITH APOLLO + WEB RESEARCH
    # -----------------------------------------------------------------
    async def generate_email(self, client_config: Dict, lead: Dict, research_data: str, retry_count: int = 0) -> Optional[Dict]:
        """
        Generate a personalized email using intelligent components from Sprints 1-3.

        Uses:
        - Intelligent hook (Sprint 2)
        - Customized value prop (Sprint 3)
        - Relevant case study (Sprint 3)
        - Quality validation (Sprint 2)
        """
        print(f"✍️ Generating email with intelligent components...")

        # Extract intelligent components stored by process_lead
        hook = lead.get('_hook', {})
        value_prop = client_config.get('value_proposition', 'our solution')
        case_study_match = lead.get('_case_study_match', {})
        apollo_insights = lead.get('_apollo_insights', {})
        web_insights = lead.get('_web_insights', {})

        # Format case study for email
        case_study_text = format_case_study(case_study_match, lead)

        # Generate dynamic opening using hook
        opening_line = generate_dynamic_opening(hook, lead)

        print(f"   🎯 Hook: {hook.get('hook_text', '')[:80]}...")
        print(f"   💼 Value Prop: {value_prop[:80]}...")
        print(f"   📊 Case Study: {case_study_text[:80]}...")

        # Determine tone style based on lead category
        tone_style = TONE_MAP.get(lead.get("lead_category", "General"), "neutral and professional")

        # Build simplified CTA (will improve in Sprint 4)
        cta = random.choice(CTAS)  # Temporary - will be replaced in Sprint 4

        # Ultra-strict email generation prompt with XML-tagged components
        prompt_template = PromptTemplate(
            input_variables=[
                "opening_line", "company_name", "value_prop", "case_study",
                "cta", "tone_style", "lead_category"
            ],
            template="""You are a B2B cold outreach copywriter. Your ONLY job is to copy text exactly as provided and assemble it into an email {value_prop}.

=== COMPONENTS (COPY CHARACTER-FOR-CHARACTER) ===

<OPENING>
{opening_line}
</OPENING>



<CASE_STUDY>
{case_study}
</CASE_STUDY>

<CTA>
{cta}
</CTA>

=== ULTRA-STRICT ASSEMBLY RULES ===

1. **COPY, DON'T WRITE**: You are NOT writing an email. You are COPYING text from between XML tags.

2. **CHARACTER-FOR-CHARACTER MATCH**:
   - Copy the text between <OPENING> tags exactly
   - Copy the text between <VALUE_PROP> tags exactly
   - Copy the text between <CASE_STUDY> tags exactly
   - Copy the text between <CTA> tags exactly
   - Do NOT paraphrase, summarize, or rewrite ANY of these components

3. **TRANSITIONS**: Add ONE short transition sentence (5-8 words max) between components only

4. **FORBIDDEN ACTIONS** (violation = automatic rejection):
   - ❌ DO NOT modify any text from XML tags
   - ❌ DO NOT add words like "Sofia", "Starteryou", "Other", or any placeholder text
   - ❌ DO NOT change capitalization or punctuation of provided components
   - ❌ DO NOT add extra instances of words (e.g., "qualified demos qualified demos")
   - ❌ DO NOT insert company names, technologies, or specifics not in the provided text
   - ❌ DO NOT use filler phrases: "hope you're well", "wanted to reach out", "following up"

5. **EMAIL STRUCTURE**:
   Line 1: Copy <OPENING> text exactly
   Line 2: Brief transition (5-8 words)
   Line 3: Copy <VALUE_PROP> text exactly
   Line 4: Copy <CASE_STUDY> text exactly
   Line 5: Copy <CTA> text exactly
   Line 6: "Best,\\nAadil"

6. **QUALITY REQUIREMENTS**:
   - Total length: 90-120 words
   - Tone: {tone_style} for {lead_category}
   - Subject: Under 50 characters, specific to {company_name}'s situation

=== OUTPUT FORMAT (JSON ONLY) ===
{{
  "subject": "Short, specific subject under 50 chars (NO placeholder words)",
  "body": "Email with exact components copied character-for-character",
  "hook_strength": 4,
  "category": "{lead_category}",
  "problem_hypothesis": "Main challenge they likely face"
}}

**FINAL REMINDER**: You are a COPY machine, not a writer. If you modify ANY text from the XML tags, the email will be rejected.

Return ONLY the JSON object. No other text.
"""
        )

        # Format the prompt with intelligent components
        formatted_prompt = prompt_template.format(
            opening_line=opening_line,
            company_name=str(lead.get("company_name", "the company")),
            value_prop=value_prop,
            case_study=case_study_text,
            cta=cta,
            tone_style=tone_style,
            lead_category=str(lead.get("lead_category", "General"))
        )
        print("prompt_template",prompt_template)
        try:
            # Generate email using ChatOpenAI
            response = await asyncio.to_thread(self.llm.invoke, formatted_prompt)

            # Parse JSON response
            email_data = json.loads(response.content)

            # Validate response structure
            required_keys = ["subject", "body", "hook_strength", "category", "problem_hypothesis"]
            if not all(key in email_data for key in required_keys):
                raise ValueError(f"LLM response missing required keys. Got: {list(email_data.keys())}")

            # Validate hook_strength is in range
            hook_strength = email_data.get("hook_strength")
            if not isinstance(hook_strength, (int, float)) or not (1 <= hook_strength <= 5):
                print(f"⚠️ Invalid hook_strength: {hook_strength}, defaulting to 3")
                email_data["hook_strength"] = 3

            # Validate subject line length
            subject = email_data.get("subject", "")
            if len(subject) > 50:
                print(f"⚠️ Subject too long ({len(subject)} chars), truncating to 50")
                email_data["subject"] = subject[:47] + "..."

            # === CRITICAL: Validate for LLM hallucinations and rewriting ===
            body = email_data.get("body", "")

            # Expanded list of hallucinated placeholder text from batch 13 & 14
            banned_hallucinations = [
                "Sofia", "Starteryou", "Other raise", "Other stage",
                "<", ">", "{", "}", "[", "]",
                "Other $", "Other funding", "your company", "your team", "your product",
                "market differentiation are"  # Grammar error pattern
            ]
            hallucination_found = False

            for hallucination in banned_hallucinations:
                if hallucination in body or hallucination in subject:
                    print(f"❌ HALLUCINATION DETECTED: '{hallucination}' found in email")
                    hallucination_found = True

            # Check for broken variable names and LLM rewriting patterns
            broken_patterns = [
                "_booked", "_rate", "_cycle", "_metric", "_value",
                "qualified demos from",  # Original broken pattern
                "first month qualified demos",  # LLM adding duplicate words
                "qualified demos qualified",  # Duplicate detection
                "qualified demos booked in first month qualified demos",  # Full duplicate phrase
                "demos booked in first month qualified demos",  # Variation
                "resulting in 12 qualified demos booked in first month qualified demos"  # Exact batch 14 error
            ]

            for broken_pattern in broken_patterns:
                if broken_pattern.lower() in body.lower():
                    print(f"❌ BROKEN PATTERN: '{broken_pattern}' found in email")
                    hallucination_found = True

            # === NEW: Character-matching validation for case study ===
            # Verify that the provided case study text appears EXACTLY in the email body
            if case_study_text and case_study_text not in body:
                print(f"❌ CASE STUDY NOT FOUND EXACTLY: LLM rewrote the case study instead of copying it")
                print(f"   Expected: '{case_study_text[:100]}...'")
                # Find what the LLM actually wrote
                if "I worked with" in body:
                    start_idx = body.index("I worked with")
                    actual_text = body[start_idx:start_idx+150]
                    print(f"   Actual: '{actual_text}...'")
                hallucination_found = True

            # === NEW: Character-matching validation for value prop ===
            # Check if value prop appears with minimal modification (allow for natural flow)
            if value_prop and value_prop not in body:
                # Allow for slight modifications in value prop (it's meant to flow naturally)
                # But check for major rewriting
                value_prop_words = set(value_prop.lower().split())
                body_words = set(body.lower().split())
                matching_words = value_prop_words.intersection(body_words)
                match_percentage = len(matching_words) / len(value_prop_words) if value_prop_words else 0

                if match_percentage < 0.7:  # Less than 70% word overlap = too much rewriting
                    print(f"❌ VALUE PROP HEAVILY REWRITTEN: Only {match_percentage:.0%} word overlap")
                    print(f"   Expected words: {value_prop_words}")
                    print(f"   Found {len(matching_words)}/{len(value_prop_words)} matching words")
                    hallucination_found = True

            # If hallucinations detected, retry once
            if hallucination_found and retry_count < 1:
                print(f"⚠️ Regenerating email due to hallucinations/rewriting (attempt {retry_count + 1}/1)")
                return await self.generate_email(client_config, lead, research_data, retry_count + 1)

            # Validate no links in body
            if "http" in body.lower() or "www." in body.lower():
                print(f"⚠️ Warning: Links detected in email body (deliverability risk)")

            print(f"✅ Email generated successfully")
            print(f"   Subject: {email_data['subject']} ({len(email_data['subject'])} chars)")
            print(f"   Hook Strength: {email_data['hook_strength']}/5")
            print(f"   Tone: {tone_style}")
            print(f"   Hypothesis: {email_data['problem_hypothesis']}")

            return email_data

        except json.JSONDecodeError as e:
            print(f"⚠️ Error parsing LLM response as JSON: {str(e)}")
            print(f"   Response content: {response.content[:200]}...")

            # Retry logic (max 2 retries)
            if retry_count < 2:
                print(f"   Retrying... (attempt {retry_count + 1}/2)")
                await asyncio.sleep(1)  # Brief delay before retry
                return await self.generate_email(client_config, lead, research_data, retry_count + 1)

            # Fallback email after retries exhausted
            print(f"   Retries exhausted, using fallback email")
            return {
                "subject": f"Quick question for {lead.get('company_name', 'you')}",
                "body": f"Hi {lead.get('first_name', 'there')},\n\nI noticed your work at {lead.get('company_name', 'your company')} and thought you might be interested in {client_config.get('value_proposition', 'our solution')}.\n\nWould you be open to a brief conversation?\n\nBest,\nAadil",
                "hook_strength": 1,
                "category": lead.get('lead_category', 'General'),
                "problem_hypothesis": "Fallback due to JSON parsing error"
            }

        except Exception as e:
            print(f"❌ Error generating email: {str(e)}")
            import traceback
            traceback.print_exc()

            # Return None to skip this lead
            return None

    def log_lead_and_email(self, client_id: int, lead: Dict, email: Dict, status: str = "processed") -> bool:
        """
        Log lead and generated email to Supabase.
        """
        try:
            # Helper function to sanitize values
            def sanitize_value(value):
                """Convert NaN, empty strings, and None to None for database insertion."""
                if pd.isna(value) or value == "" or value is None:
                    return None
                return str(value).strip() if not isinstance(value, (int, float)) else value

            # Insert lead into leads table
            lead_data = {
                "client_id": client_id,
                "name": sanitize_value(lead.get("name")),
                "role": sanitize_value(lead.get("role")),
                "company_name": sanitize_value(lead.get("company_name")),
                "company_website": sanitize_value(lead.get("company_website")),
                "status": status
            }

            # Add optional email field
            if "email" in lead:
                email_val = sanitize_value(lead.get("email"))
                if email_val is not None:
                    lead_data["email"] = email_val

            # Insert lead into database
            lead_response = self.supabase.table("leads").insert(lead_data).execute()

            if not lead_response.data or len(lead_response.data) == 0:
                print("⚠️ Failed to insert lead into database")
                return False

            lead_id = lead_response.data[0]["id"]
            print(f"✅ Lead logged with ID: {lead_id}")

            # Insert email into sent_emails table
            if status == "processed" and email:
                email_data = {
                    "client_id": client_id,
                    "lead_id": lead_id,
                    "subject": email.get("subject"),
                    "body": email.get("body"),
                    "research_hook": lead.get("personalization_summary", "")[:500]
                }

                email_response = self.supabase.table("sent_emails").insert(email_data).execute()

                if email_response.data and len(email_response.data) > 0:
                    print(f"✅ Email logged with ID: {email_response.data[0]['id']}")
                else:
                    print("⚠️ Failed to insert email into database")
                    return False

            return True

        except Exception as e:
            print(f"❌ Error logging to database: {str(e)}")
            import traceback
            traceback.print_exc()
            return False

    async def process_lead(self, lead: Dict, client_id: int, client_config: Dict):
        """
        Process a single lead using intelligent research and hook generation (Sprints 1-3).

        Workflow:
        1. Extract deep Apollo insights (Sprint 1)
        2. Web research + structured analysis (Sprint 1)
        3. Competitor landscape research (Sprint 1)
        4. Build intelligent hook (Sprint 2)
        5. Select relevant case study (Sprint 3)
        6. Customize value proposition (Sprint 3)
        7. Generate email with intelligent components
        8. Validate email quality (Sprint 2)
        9. Log to database
        """
        company_name = lead.get("company_name", "Unknown")
        lead_name = lead.get("name", "Unknown")

        print(f"\n{'='*60}")
        print(f"Processing: {lead_name} at {company_name}")
        print(f"Category: {lead.get('lead_category', 'General')}")
        print(f"{'='*60}")

        try:
            # Skip leads without email
            if not lead.get("email") or lead.get("email") == "":
                print(f"⚠️ Skipping {lead_name} - no email address")
                return

            # === SPRINT 1: DEEP RESEARCH LAYER ===

            # Step 1: Extract deep Apollo insights
            print(f"\n[APOLLO INSIGHTS] Extracting intelligence from Apollo data...")
            apollo_insights = extract_deep_apollo_insights(lead)
            print(f"✅ Apollo Insights: Data completeness {apollo_insights['data_completeness_score']}%")
            print(f"   Priority insights: {len(apollo_insights['priority_insights'])} found")

            # Step 2: Web research + structured analysis
            print(f"\n[WEB RESEARCH] Scraping company website...")
            raw_website_data = await self.research_lead(lead)

            # Analyze web research with structured extraction
            web_insights = await self.analyze_web_research(raw_website_data, lead)
            print(f"   Web research confidence: {web_insights['research_confidence']}%")

            # Step 3: Competitor landscape research
            competitor_insights = await self.research_competitor_landscape(lead, apollo_insights)

            # === SPRINT 2: INTELLIGENT HOOK GENERATION ===

            # Step 4: Build intelligent hook using 3-tier priority system
            print(f"\n[HOOK GENERATION] Building intelligent hook...")
            hook = build_intelligent_hook(apollo_insights, web_insights, lead)

            # === SPRINT 3: VALUE PROP & CASE STUDY ===

            # Step 5: Select relevant case study
            print(f"\n[CASE STUDY] Matching relevant case study...")
            case_study_match = select_relevant_case_study(lead, apollo_insights)
            print(f"   Match score: {case_study_match['match_score']}/100")
            print(f"   Reasons: {', '.join(case_study_match['match_reasons'])}")

            # Step 6: Customize value proposition
            print(f"\n[VALUE PROP] Customizing value proposition...")
            value_prop = customize_value_prop(
                lead.get('lead_category', 'General'),
                apollo_insights,
                hook
            )
            print(f"   Value prop: {value_prop[:80]}...")

            # Store insights in lead dict for generate_email
            lead['_apollo_insights'] = apollo_insights
            lead['_web_insights'] = web_insights
            lead['_competitor_insights'] = competitor_insights
            lead['_hook'] = hook
            lead['_case_study_match'] = case_study_match
            lead['_value_prop'] = value_prop

            # Step 7: Generate personalized email using intelligent components
            email = await self.generate_email(client_config, lead, raw_website_data)

            if email is None:
                print(f"❌ Failed to generate email for {lead_name}, skipping")
                self.log_lead_and_email(client_id, lead, None, status="error")
                return

            # === SPRINT 2: EMAIL QUALITY VALIDATION ===

            # Step 8: Validate email quality
            print(f"\n[QUALITY CHECK] Validating email quality...")
            quality_result = validate_email_quality(
                email.get('body', ''),
                email.get('subject', ''),
                lead
            )

            print(f"   Quality Score: {quality_result['quality_score']}/10")
            print(f"   Passed: {'✅ YES' if quality_result['passed'] else '❌ NO'}")

            if quality_result['issues']:
                print(f"   Issues found:")
                for issue in quality_result['issues']:
                    print(f"      - {issue}")

            if quality_result['banned_phrases_found']:
                print(f"   ⚠️ BANNED PHRASES: {', '.join(quality_result['banned_phrases_found'])}")

            # Store quality metrics in email data
            email['quality_score'] = quality_result['quality_score']
            email['quality_passed'] = quality_result['passed']
            email['quality_issues'] = quality_result['issues']

            # Step 9: Log to database
            success = self.log_lead_and_email(client_id, lead, email, status="processed")

            if success:
                print(f"✅ Successfully processed {lead_name}")
                print(f"   Hook Tier: {hook['tier']} (Score: {hook['hook_score']}/100)")
                print(f"   Quality: {quality_result['quality_score']}/10")
            else:
                print(f"⚠️ Processed but failed to log {lead_name}")

        except Exception as e:
            print(f"❌ Error processing {lead_name}: {str(e)}")
            import traceback
            traceback.print_exc()
            # Log lead with error status
            self.log_lead_and_email(client_id, lead, None, status="error")

    async def run(self, client_id: int, csv_file_path: str):
        """
        Main execution method: orchestrates the entire lead processing workflow.
        """
        print("\n" + "="*60)
        print("HEADLESS B2B LEAD GENERATION AGENT (V3 - Apollo Enhanced)")
        print("="*60 + "\n")

        # Step 1: Fetch client configuration
        try:
            self.client_config = self.fetch_client_config(client_id)
        except ValueError as e:
            print(f"❌ {str(e)}")
            return

        # Step 2: Batch Duplicate Checking
        print("[DEDUPE] Fetching existing leads to prevent duplicates...")
        try:
            response = self.supabase.table("leads").select("company_website").eq("client_id", client_id).execute()
            existing_leads_set = {lead['company_website'] for lead in response.data}
            print(f"✅ Found {len(existing_leads_set)} existing leads in database.")
        except Exception as e:
            print(f"⚠️ Could not fetch existing leads: {str(e)}. Proceeding without duplicate check.")
            existing_leads_set = set()

        # Step 3: Load leads from Apollo CSV
        leads = self.load_leads_from_csv(csv_file_path)
        if not leads:
            print("❌ No leads to process. Exiting.")
            return

        # Step 4: Filter out duplicates
        leads_to_process = [lead for lead in leads if lead.get("company_website") not in existing_leads_set]

        if len(leads_to_process) < len(leads):
            print(f"⏭️ Skipping {len(leads) - len(leads_to_process)} duplicate leads (already in DB).")

        if not leads_to_process:
            print("❌ No new leads to process. Exiting.")
            return

        print(f"\n[PROCESSING] Starting to process {len(leads_to_process)} new leads in batches of {BATCH_SIZE}...\n")

        # Step 5: Process leads in parallel batches
        for i in range(0, len(leads_to_process), BATCH_SIZE):
            batch = leads_to_process[i:i + BATCH_SIZE]
            print(f"\n--- Processing Batch {i//BATCH_SIZE + 1}/{(len(leads_to_process) // BATCH_SIZE) + 1} ---")

            tasks = []
            for lead in batch:
                tasks.append(self.process_lead(lead, client_id, self.client_config))

            # Run all tasks in this batch concurrently
            await asyncio.gather(*tasks)

            print(f"--- Batch Complete ---")

        print("\n" + "="*60)
        print("✅ PROCESSING COMPLETE")
        print("="*60)


async def main():
    """Main entry point for the script."""
    agent = LeadGenerationAgent()
    await agent.run(CLIENT_ID_FOR_THIS_RUN, CSV_FILE_PATH)


if __name__ == "__main__":
    asyncio.run(main())
