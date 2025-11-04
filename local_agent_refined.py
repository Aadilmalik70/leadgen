"""
Headless B2B Lead Generation Agent - INTEGRATED VERSION v5.0
All enhancement modules integrated: Enhanced Scraper, Hook Generator, Email Frameworks, Case Study Library

== V5 Enhancements (Fully Integrated) ==
- Enhanced web scraper with BeautifulSoup for structured data extraction
- Hook generator with 15+ hook types and quality scoring
- Email framework manager with 15+ different structures
- Case study library with 25+ stories and intelligent matching
- Removed: Old WebBaseLoader, generic templates, "Limited information" fallback
- Clean, modular architecture with separation of concerns
"""

import os
import asyncio
import json
import pandas as pd
import re


def _norm_domain(url: str) -> str:
    if not url: return ""
    url = url.strip().lower()
    url = re.sub(r'^https?://', '', url)
    url = url.replace('www.', '').strip('/')
    return url

def _score_web_research(insights: dict) -> dict:
    from datetime import datetime, timezone
    def freshness_weight(iso_date):
        try:
            d = datetime.fromisoformat(str(iso_date).replace('Z','+00:00'))
            days = (datetime.now(timezone.utc) - d).days
            if days <= 30: return 1.0
            if days <= 90: return 0.7
            return 0.3
        except Exception:
            return 0.4
    w = {"site":0.28, "news":0.22, "careers":0.18, "linkedin":0.16, "github":0.08, "dns":0.08}
    breakdown = {"site":0,"news":0,"careers":0,"linkedin":0,"github":0,"dns":0}
    events = insights.get("recent_events", []) or []
    for ev in events:
        src = (ev or {}).get("source","site")
        breakdown[src] = breakdown.get(src,0) + 10 * freshness_weight((ev or {}).get("date",""))
    if (insights.get("hiring_signals",{}) or {}).get("open_roles_count",0) > 0:
        breakdown["careers"] += 10
    if insights.get("tech_signals"):
        breakdown["dns"] += 8
    if insights.get("headcount_trend"):
        breakdown["linkedin"] += 8
    if (insights.get("content_signals",{}) or {}).get("cadence_per_30d",0) > 0:
        breakdown["site"] += 6
    score = 0
    for src,val in breakdown.items():
        score += w.get(src,0) * val
    insights["confidence_breakdown"] = breakdown
    insights["research_confidence"] = int(min(100, round(score)))
    return insights

from dotenv import load_dotenv
from supabase import create_client, Client
from langchain_openai import ChatOpenAI
from typing import Dict, List, Optional

# Import enhancement modules
from hook_generator import HookGenerator
from email_frameworks import EmailFrameworkManager
from case_study_library import CaseStudyLibrary
from advanced_adapter import AdvancedScraperAdapter
from personalization_context_builder import PersonalizationContextBuilder

# Load environment variables
load_dotenv()

# Configuration
CLIENT_ID_FOR_THIS_RUN = 2
CSV_FILE_PATH = "apollo-contacts-export (1).csv"
BATCH_SIZE = 5

# Supabase connection
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_KEY")


if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError("Supabase URL/KEY missing. Set SUPABASE_URL and SUPABASE_SERVICE_KEY in environment variables.")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


def extract_deep_apollo_insights(lead: Dict) -> Dict:
    """
    Extract actionable insights from Apollo's 60+ columns.
    
    Returns structured dict with funding, growth, contact, and firmographic insights.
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
    max_data_points = 20
    
    # === FUNDING INTELLIGENCE ===
    funding = str(lead.get("latest_funding", "")).strip()
    funding_amt = str(lead.get("funding_amount", "")).strip()
    last_raised = str(lead.get("last_raised_at", "")).strip()
    
    if funding and funding.lower() not in ['', 'nan', 'none', 'other', 'unknown']:
        data_points += 1
        insights["funding_insights"]["stage"] = funding
        
        if funding_amt and funding_amt.lower() not in ['', 'nan', 'none']:
            data_points += 1
            insights["funding_insights"]["formatted_amount"] = funding_amt
            insights["priority_insights"].append(f"Raised {funding_amt} in {funding} funding")
        
        if last_raised:
            insights["funding_insights"]["last_raised"] = last_raised
            # Calculate recency
            try:
                from datetime import datetime
                raised_date = datetime.fromisoformat(last_raised.replace('Z', '+00:00'))
                days_ago = (datetime.now() - raised_date).days
                if days_ago < 90:
                    insights["funding_insights"]["recency"] = "fresh"
                    data_points += 2
                elif days_ago < 180:
                    insights["funding_insights"]["recency"] = "recent"
                    data_points += 1
            except:
                pass
    
    # === GROWTH SIGNALS ===
    employees = lead.get("employees")
    if employees:
        try:
            emp_count = int(float(employees))
            data_points += 1
            insights["growth_signals"]["employee_count"] = emp_count
            
            # Classify growth stage
            if emp_count < 25:
                insights["growth_signals"]["growth_stage"] = "early_stage"
            elif emp_count < 100:
                insights["growth_signals"]["growth_stage"] = "growth_stage"
            else:
                insights["growth_signals"]["growth_stage"] = "scale_stage"
            
            insights["priority_insights"].append(f"{emp_count} employees")
        except:
            pass
    
    industry = str(lead.get("industry", "")).strip()
    if industry and industry.lower() not in ['', 'nan', 'none']:
        data_points += 1
        insights["firmographic_context"]["industry"] = industry
    
    # === ENGAGEMENT SIGNALS ===
    technologies = str(lead.get("technologies", "")).strip()
    if technologies and technologies.lower() not in ['', 'nan', 'none']:
        tech_list = [t.strip() for t in technologies.split(',')]
        insights["engagement_signals"]["primary_tools"] = tech_list[:5]
        insights["engagement_signals"]["tech_stack_count"] = len(tech_list)
        data_points += 1
    
    # === CONTACT INSIGHTS ===
    title = str(lead.get("title", "")).strip()
    seniority = str(lead.get("seniority", "")).strip()
    department = str(lead.get("department", "")).strip()
    
    if title:
        insights["contact_insights"]["title"] = title
        data_points += 1
    if seniority:
        insights["contact_insights"]["seniority"] = seniority
        data_points += 1
    if department:
        insights["contact_insights"]["department"] = department
        data_points += 1
    
    # === DATA COMPLETENESS SCORE ===
    completeness = int((data_points / max_data_points) * 100)
    insights["data_completeness_score"] = min(completeness, 100)
    
    return insights


def categorize_lead(lead: Dict, apollo_insights: Dict) -> str:
    """
    Categorize lead for appropriate tone/approach selection.
    """
    department = str(lead.get("department", "")).lower()
    seniority = str(lead.get("seniority", "")).lower()
    title = str(lead.get("title", "")).lower()
    
    # Category priority: Seniority > Department > Default
    if any(word in seniority or word in title for word in ['ceo', 'founder', 'president', 'c-level', 'chief']):
        return "Executive"
    elif any(word in department or word in title for word in ['marketing', 'brand', 'content', 'growth']):
        return "Marketing"
    elif any(word in department or word in title for word in ['sales', 'revenue', 'business development', 'bdr', 'sdr']):
        return "Sales"
    elif any(word in department or word in title for word in ['engineering', 'technical', 'developer', 'cto', 'tech']):
        return "Tech"
    elif any(word in department or word in title for word in ['operations', 'ops', 'coo', 'chief operating']):
        return "Operations"
    
    return "General"


def format_events(evts: list) -> str:
    out = []
    try:
        evts_sorted = sorted(evts or [], key=lambda e: (e or {}).get('date',''), reverse=True)[:2]
        for ev in evts_sorted:
            date = (ev or {}).get('date','?')
            etype = ((ev or {}).get('type','event') or 'event').title()
            title = (ev or {}).get('title','')
            out.append(f"- [{date}] {etype}: {title}")
    except Exception:
        pass
    return "\n".join(out) if out else "- (no high-signal events)"

PAIN_MAP = {
  'Executive': {'pain':'context switching & pipeline visibility', 'win':'more founder time + forecastable top-of-funnel'},
  'Sales': {'pain':'prospecting bandwidth & pre-qualification', 'win':'more meetings from same sends'},
  'Marketing': {'pain':'research depth for ABM lists', 'win':'richer, signal-based personalization'},
  'Tech': {'pain':'demos with wrong ICP wasting cycles', 'win':'fewer low-fit calls via pre-qual'},
  'Operations': {'pain':'manual, brittle workflows', 'win':'stable pipeline ops'}
}

class LeadGenerationAgent:
    """
    Main agent class with integrated enhancement modules.
    """
    
    def __init__(self):
        """Initialize agent with all enhancement modules."""
        self.supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0.85,  # Higher for more variety
            api_key=OPENAI_API_KEY
        )
        
        # Initialize enhancement modules
        print("[INIT] Initializing enhancement modules...")
        self.enhanced_scraper = AdvancedScraperAdapter()
        self.hook_generator = HookGenerator()
        self.framework_manager = EmailFrameworkManager()
        self.case_study_library = CaseStudyLibrary()
        print("✅ All modules initialized\n")
        
        self.client_config = None
    
    def fetch_client_config(self, client_id: int) -> Dict:
        """Fetch client configuration from database."""
        try:
            response = self.supabase.table("clients").select("*").eq("id", client_id).single().execute()
            
            if not response.data:
                raise ValueError(f"Client {client_id} not found")
            
            config = response.data
            print(f"✅ Client Config Loaded: {config.get('name', 'Unknown')}")
            return config
            
        except Exception as e:
            raise ValueError(f"Failed to fetch client config: {str(e)}")
    
    def load_leads_from_csv(self, csv_path: str) -> List[Dict]:
        """Load and parse leads from Apollo CSV export."""
        try:
            df = pd.read_csv(csv_path)
            leads = df.to_dict('records')
            
            # Clean and standardize field names
            for lead in leads:
                # Convert all keys to lowercase with underscores
                cleaned_lead = {}
                for key, value in lead.items():
                    cleaned_key = key.lower().replace(' ', '_').replace('-', '_')
                    cleaned_lead[cleaned_key] = value
                lead.update(cleaned_lead)
            
            print(f"✅ Loaded {len(leads)} leads from CSV")
            return leads
            
        except Exception as e:
            print(f"❌ Failed to load CSV: {str(e)}")
            return []
    
    async def research_lead(self, lead: Dict) -> Dict:
        """
        Research lead using enhanced scraper.
        Returns structured insights instead of raw text.
        """
        return await self.enhanced_scraper.research_lead(lead)
    
    async def generate_email(self, client_config: Dict, lead: Dict, research_data: Dict) -> Optional[Dict]:
        """
        Generate email using integrated modules, PersonalizationContext, and LLM.
        Enhanced with rich context building for deep personalization.
        """
        try:
            # Get prepared components from lead dict
            hook = lead.get('_hook', {})
            framework_selection = lead.get('_framework')  # Now a dict with framework + reasoning
            case_study_match = lead.get('_case_study_match')  # Now full match object
            apollo_insights = lead.get('_apollo_insights', {})
            web_insights = lead.get('_web_insights', {})

            if not hook or not framework_selection:
                print("❌ Missing required components (hook or framework)")
                return None

            # Extract framework from selection dict (new structure)
            framework = framework_selection.get('framework') if isinstance(framework_selection, dict) else framework_selection

            # Build PersonalizationContext using all research data
            print("[STEP 6.1/7] Building PersonalizationContext...")
            context_builder = PersonalizationContextBuilder()
            context = context_builder.build_context(
                lead=lead,
                apollo_insights=apollo_insights,
                web_insights=web_insights,
                hook_result=hook,
                framework_selection=framework_selection if isinstance(framework_selection, dict) else {'framework': framework_selection, 'selection_reasoning': {}},
                case_study_match=case_study_match
            )

            # Build basic lead info
            first_name = str(lead.get("first_name", "")).strip()
            company_name = str(lead.get("company_name", "")).strip()
            title = str(lead.get("title", "")).strip()

            # Build enhanced LLM prompt with PersonalizationContext
            prompt = f"""You are writing a highly personalized B2B sales email for ProspectBot, an autonomous AI agent.

CRITICAL REQUIREMENTS:
1. Every email must be UNIQUE - no template phrases whatsoever
2. Follow the {framework.name} structure: {' → '.join(framework.structure)}
3. Keep tone: {framework.tone_style}
4. Target length: ~{framework.avg_word_count} words
5. Use ALL context sections below for deep personalization
6. NO phrases like "I'm reaching out", "I wanted to", "I hope this email finds you well"
7. Make EVERY sentence prove you researched them specifically

═══════════════════════════════════════════
PRIMARY HOOK (Tier: {hook['tier']}, Score: {hook['score']}/100)
Source: {hook.get('source', 'research')} | Signals: {', '.join(hook.get('signals_used', [])[:3])}
───────────────────────────────────────────
{hook['text']}
═══════════════════════════════════════════

COMPANY INTELLIGENCE:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Current Stage: {context['company_narrative']['current_stage']}
Growth Trajectory: {context['company_narrative']['growth_trajectory']}
Strategic Focus: {context['company_narrative']['strategic_focus']}
Maturity Level: {context['company_narrative']['maturity_level']}

TIMING & URGENCY (Why NOW matters):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Primary Trigger: {context['timing_signals']['primary_trigger']}
Why Now: {context['timing_signals']['why_now_matters']}
Urgency Indicators:
{chr(10).join(['  • ' + ind for ind in context['timing_signals']['urgency_indicators']])}

LIKELY CHALLENGES (Show you understand their world):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{chr(10).join(['  • ' + pain for pain in context['pain_indicators']['likely_challenges']])}
Based on: {', '.join(context['pain_indicators']['data_sources'])}

CREDIBILITY BUILDERS (Prove you did homework):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{chr(10).join(['  • ' + cred for cred in context['credibility_builders']['show_understanding']])}

Industry Benchmark:
{context['credibility_builders']['relevant_benchmarks']}

SECONDARY PERSONALIZATION HOOKS (Weave throughout):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{chr(10).join(['  • ' + hook for hook in context['secondary_hooks'][:3]])}

FRAMEWORK GUIDANCE:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Chosen: {context['framework_reasoning']['framework_chosen']}
Why: {context['framework_reasoning']['why_chosen']}
Tone: {context['framework_reasoning']['tone_guidance']}
Structure: {' → '.join(framework.structure)}

PROOF - CASE STUDY:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Relevance: {context['case_study_relevance']['why_this_matches']}
Specific Parallels: {', '.join(context['case_study_relevance']['specific_parallels'])}

{case_study_match.get('case_study_text', '') if case_study_match else 'Similar companies see 3-5x improvement in SDR productivity'}

VALUE PROPOSITION (AI Agent Focus):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ProspectBot is an autonomous AI agent that handles end-to-end prospecting:
• Researches every lead (web scraping, company news, hiring signals)
• Generates personalized hooks and email copy
• Maintains conversation quality at scale
• Frees your team to focus on closing deals, not research

INSTRUCTIONS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
1. Start with primary hook - weave it naturally using source context
2. Follow {framework.name} structure precisely ({' → '.join(framework.structure)})
3. Integrate 2-3 secondary hooks throughout the body to maintain specificity
4. Reference specific company context to demonstrate deep research
5. Connect their likely challenges to AI agent automation solution
6. Use credibility builders to prove you did homework
7. Include case study and explain WHY it's relevant to their situation
8. Emphasize AI agent = quality research at scale (solves their exact problem)
9. Maintain {framework.tone_style} tone throughout
10. End with clear, casual CTA appropriate for {framework.tone_style}

Subject line: Create unique subject under 50 characters. DO NOT use "AI Agent", "ProspectBot".
Be ultra-specific to their situation using company intelligence above.

Format:
Subject: [subject line]
---
[email body]

Signature:
ProspectBot (Autonomous Sales Agent)
"""
            
            # Call LLM
            response = await self.llm.ainvoke(prompt)
            email_text = response.content
            
            # Parse subject and body
            parts = email_text.split('---', 1)
            if len(parts) != 2:
                print("⚠️ Could not parse subject/body separator")
                return None
            
            subject_part = parts[0].strip()
            body_part = parts[1].strip()
            
            # Extract subject
            subject = subject_part.replace('Subject:', '').strip()
            
            # Clean body (remove signature line if it exists)
            body_lines = body_part.split('\n')
            clean_body_lines = []
            for line in body_lines:
                if 'ProspectBot' in line and 'Autonomous' in line:
                    break
                clean_body_lines.append(line)
            
            body = '\n'.join(clean_body_lines).strip()
            
            # Add signature
            body += "\n\nProspectBot (Autonomous Sales Agent)"
            
            email_data = {
                'subject': subject,
                'body': body,
                'framework_used': framework.name,
                'hook_tier': hook['tier'],
                'hook_score': hook['score'],
                'research_confidence': web_insights.get('research_confidence', 0)
            }
            
            print(f"✅ Email generated")
            print(f"   Subject: {subject[:50]}...")
            print(f"   Framework: {framework.name}")
            print(f"   Length: {len(body.split())} words")
            
            return email_data
            
        except Exception as e:
            print(f"❌ Email generation failed: {str(e)}")
            import traceback
            traceback.print_exc()
            return None
    
    def log_lead_and_email(self, client_id: int, lead: Dict, email: Optional[Dict], status: str = "processed") -> bool:
        """Log lead and generated email to database."""
        try:
            # Extract company website with multiple fallback column names
            company_website = (
                lead.get("company_website") or
                lead.get("Company Website") or
                lead.get("website") or
                lead.get("Website") or
                lead.get("Company_Website") or
                lead.get("website_url") or
                ""
            )
            company_website = str(company_website).strip()
            company_website = _norm_domain(company_website)

            # Prepare lead data
            lead_data = {
                "client_id": client_id,
                "first_name": str(lead.get("first_name", "")).strip(),
                "last_name": str(lead.get("last_name", "")).strip(),
                "email": str(lead.get("email", "")).strip(),
                "company_name": str(lead.get("company_name", "")).strip(),
                "company_website": company_website,
                "title": str(lead.get("title", "")).strip(),
                "seniority": str(lead.get("seniority", "")).strip(),
                "department": str(lead.get("department", "")).strip(),
                "industry": str(lead.get("industry", "")).strip(),
                "employees": lead.get("employees"),
                "city": str(lead.get("city", "")).strip(),
                "state": str(lead.get("state", "")).strip(),
                "country": str(lead.get("country", "")).strip(),
                "lead_category": lead.get("lead_category", "General"),
                "apollo_data": json.dumps(lead.get('_apollo_insights', {})),
                "web_research_data": json.dumps(lead.get('_web_insights', {}))
            }
            
            # Insert lead
            lead_response = self.supabase.table("leads").insert(lead_data).execute()

            if not lead_response.data or len(lead_response.data) == 0:
                print(f"⚠️ Failed to insert lead")
                return False

            lead_id = lead_response.data[0]["id"]
            
            # Insert email if generated
            if email and status == "processed":
                email_data = {
                    "client_id": client_id,
                    "lead_id": lead_id,
                    "subject": email.get('subject', ''),
                    "body": email.get('body', ''),
                    "research_hook": lead.get('_hook', {}).get('text', ''),
                    "email_status": "pending",
                    "framework_used": email.get('framework_used'),
                    "hook_tier": email.get('hook_tier'),
                    "hook_score": email.get('hook_score'),
                    'hook_source': (lead.get('_hook', {}) or {}).get('source'),
                    "research_confidence": email.get('research_confidence', 0)
                }
                
                email_response = self.supabase.table("emails").insert(email_data).execute()
                
                if not email_response.data:
                    print(f"⚠️ Failed to insert email")
                    return False
            
            return True
            
        except Exception as e:
            print(f"⚠️ Database logging failed: {str(e)}")
            return False
    
    async def process_lead(self, lead: Dict, client_id: int, client_config: Dict):
        """
        Process a single lead: research → hook → framework → case study → email.
        """
        lead_name = f"{lead.get('first_name', '')} {lead.get('last_name', '')}"
        company_name = lead.get('company_name', 'Unknown')
        
        print(f"\n{'='*70}")
        print(f"Processing: {lead_name} at {company_name}")
        print(f"{'='*70}")
        
        try:
            # Skip leads without email
            if not lead.get("email") or lead.get("email") == "":
                print(f"⚠️ Skipping {lead_name} - no email address")
                return
            
            # === STEP 1: Extract Apollo Insights ===
            print(f"\n[STEP 1/7] Extracting Apollo insights...")
            apollo_insights = extract_deep_apollo_insights(lead)
            print(f"✅ Data completeness: {apollo_insights['data_completeness_score']}%")
            print(f"   Priority insights: {len(apollo_insights['priority_insights'])}")
            
            # === STEP 2: Categorize Lead ===
            lead_category = categorize_lead(lead, apollo_insights)
            lead['lead_category'] = lead_category
            print(f"✅ Lead category: {lead_category}")
            
            # === STEP 3: Web Research ===
            print(f"\n[STEP 2/7] Researching company website...")
            web_insights = await self.research_lead(lead)
            print(f" Research : {web_insights}%")
            print(f"   Events found: {len(web_insights.get('recent_events', []))}")
            print(f"   Hiring signals: {web_insights.get('hiring_signals', {}).get('open_roles_count', 0)} open roles")
            
            # === STEP 4: Generate Hook ===
            print(f"\n[STEP 3/7] Generating hook...")
            hook_result = self.hook_generator.generate_hook(lead, apollo_insights, web_insights)
            
            if hook_result is None:
                print(f"⚠️ No quality hook found (all hooks scored <40) - skipping lead")
                self.log_lead_and_email(client_id, lead, None, status="skipped_no_hook")
                return
            
            print(f"✅ Hook generated")
            print(f"   Tier: {hook_result['tier']} | Score: {hook_result['score']}/100")
            print(f"   Source: {hook_result['source']}")
            print(f"   Text: {hook_result['text'][:80]}...")
            
            # === STEP 5: Select Email Framework ===
            print(f"\n[STEP 4/7] Selecting email framework...")
            framework_selection = self.framework_manager.select_framework(
                lead=lead,
                apollo_insights=apollo_insights,
                web_insights=web_insights,
                hook_data=hook_result
            )
            # Extract framework from selection dict (now returns dict with framework + reasoning)
            framework = framework_selection['framework']
            print(f"✅ Framework: {framework.name}")
            print(f"   Style: {framework.tone_style}")
            print(f"   Target length: {framework.avg_word_count} words")
            print(f"   Selection reasoning: {framework_selection['selection_reasoning']['why_chosen'][:60]}...")
            
            # === STEP 6: Match Case Study ===
            print(f"\n[STEP 5/7] Matching case study...")
            matched_studies = self.case_study_library.find_best_matches(
                lead=lead,
                apollo_insights=apollo_insights,
                web_insights=web_insights,
                top_n=3
            )

            if not matched_studies:
                print("⚠️ No relevant case studies found - using default")
                case_study_match = {
                    'case_study_text': "I've helped similar companies improve their outbound results through targeted, personalized outreach.",
                    'relevance_score': 50,
                    'match_reasons': ['Similar company profile']
                }
            else:
                best_match = matched_studies[0]
                case_study = best_match['case_study']
                print(f"✅ Case study: {case_study.id}")
                print(f"   Relevance: {best_match['relevance_score']}/100")
                print(f"   Reasons: {', '.join(best_match['match_reasons'][:2])}")

                # Format case study (rotate through styles for variety)
                import random
                format_style = random.choice(['default', 'metric_focused', 'problem_solution', 'minimal'])
                case_study_text = self.case_study_library.format_case_study(case_study, format_style)

                # Store full match object with formatted text
                case_study_match = {
                    'case_study_text': case_study_text,
                    'relevance_score': best_match['relevance_score'],
                    'match_reasons': best_match['match_reasons'],
                    'case_study_id': case_study.id
                }

            # === STEP 7: Store Data in Lead Dict ===
            lead['_apollo_insights'] = apollo_insights
            lead['_web_insights'] = web_insights
            lead['_hook'] = hook_result
            lead['_framework'] = framework_selection  # Store full selection dict (framework + reasoning)
            lead['_case_study_match'] = case_study_match  # Store full match object
            
            # === STEP 8: Generate Email ===
            print(f"\n[STEP 6/7] Generating email...")
            email = await self.generate_email(client_config, lead, web_insights)
            
            if email is None:
                print(f"❌ Failed to generate email for {lead_name}")
                self.log_lead_and_email(client_id, lead, None, status="error_generation")
                return
            
            # === STEP 9: Log to Database ===
            print(f"\n[STEP 7/7] Logging to database...")
            success = self.log_lead_and_email(client_id, lead, email, status="processed")
            
            if success:
                print(f"\n{'='*70}")
                print(f"✅ SUCCESSFULLY PROCESSED: {lead_name}")
                print(f"   Hook Score: {hook_result['score']}/100")
                print(f"   Framework: {framework.name}")
                print(f"   Research Confidence: {web_insights['research_confidence']}%")
                print(f"{'='*70}")
            else:
                print(f"⚠️ Processed but failed to log {lead_name}")
        
        except Exception as e:
            print(f"❌ Error processing {lead_name}: {str(e)}")
            import traceback
            traceback.print_exc()
            self.log_lead_and_email(client_id, lead, None, status="error")
    
    async def run(self, client_id: int, csv_file_path: str):
        """
        Main execution method.
        """
        print("\n" + "="*70)
        print("HEADLESS B2B LEAD GENERATION AGENT v5.0")
        print("Integrated: Enhanced Scraper + Hook Generator + Frameworks + Case Studies")
        print("="*70 + "\n")
        
        # Fetch client config
        try:
            self.client_config = self.fetch_client_config(client_id)
        except ValueError as e:
            print(f"❌ {str(e)}")
            return
        
        # Batch duplicate checking
        print("[DEDUPE] Fetching existing leads...")
        try:
            response = self.supabase.table("leads").select("company_website").eq("client_id", client_id).execute()
            existing_leads_set = {_norm_domain(lead['company_website']) for lead in response.data}
            print(f"✅ Found {len(existing_leads_set)} existing leads in database\n")
        except Exception as e:
            print(f"⚠️ Could not fetch existing leads: {str(e)}")
            existing_leads_set = set()
        
        # Load leads from CSV
        leads = self.load_leads_from_csv(csv_file_path)
        if not leads:
            print("❌ No leads to process. Exiting.")
            return
        
        # Filter duplicates - use same fallback logic for website extraction
        def get_website(lead):
            """Extract website from lead using fallback column names."""
            website = (
                lead.get("company_website") or
                lead.get("Company Website") or
                lead.get("website") or
                lead.get("Website") or
                lead.get("Company_Website") or
                lead.get("website_url") or
                ""
            )
            return str(website).strip()

        leads_to_process = [lead for lead in leads if _norm_domain(get_website(lead)) not in existing_leads_set]
        
        if len(leads_to_process) < len(leads):
            print(f"⏭️ Skipping {len(leads) - len(leads_to_process)} duplicate leads\n")
        
        if not leads_to_process:
            print("❌ No new leads to process. Exiting.")
            return
        
        print(f"[PROCESSING] Starting {len(leads_to_process)} leads in batches of {BATCH_SIZE}...\n")
        
        # Process in batches
        for i in range(0, len(leads_to_process), BATCH_SIZE):
            batch = leads_to_process[i:i + BATCH_SIZE]
            batch_num = i // BATCH_SIZE + 1
            total_batches = (len(leads_to_process) // BATCH_SIZE) + 1
            
            print(f"\n{'#'*70}")
            print(f"# BATCH {batch_num}/{total_batches}")
            print(f"{'#'*70}")
            
            tasks = [self.process_lead(lead, client_id, self.client_config) for lead in batch]
            await asyncio.gather(*tasks)
            
            print(f"\n✅ Batch {batch_num} complete")
        
        print("\n" + "="*70)
        print("✅ ALL PROCESSING COMPLETE")
        print("="*70)


async def main():
    """Main entry point."""
    agent = LeadGenerationAgent()
    await agent.run(CLIENT_ID_FOR_THIS_RUN, CSV_FILE_PATH)


if __name__ == "__main__":
    asyncio.run(main())