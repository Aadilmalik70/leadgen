"""
Email Framework System
12+ different email structures to eliminate repetition
Smart framework selection based on lead characteristics
"""

from typing import Dict, List, Optional
import random
from dataclasses import dataclass


@dataclass
class EmailFramework:
    """Define structure and characteristics of an email framework."""
    name: str
    structure: List[str]
    description: str
    best_for: List[str]
    avg_word_count: int
    tone_style: str
    example_flow: str


class EmailFrameworkManager:
    """Manages email frameworks and selects appropriate one for each lead."""
    
    def __init__(self):
        self.frameworks = self._initialize_frameworks()
        self.performance_weights = {name: 1.0 for name in self.frameworks.keys()}
    
    def _initialize_frameworks(self) -> Dict[str, EmailFramework]:
        """Initialize all email frameworks."""
        return {
            "insight_first": EmailFramework(
                name="insight_first",
                structure=["hook", "insight", "implication", "solution", "proof", "cta"],
                description="Lead with a specific insight about their business",
                best_for=["Executive", "Strategic roles", "Data-rich leads"],
                avg_word_count=110,
                tone_style="analytical",
                example_flow="Your tech stack suggests X → This means Y → We solve with Z"
            ),
            
            "problem_agitate": EmailFramework(
                name="problem_agitate",
                structure=["hook", "problem", "consequences", "solution", "proof", "cta"],
                description="Identify problem, amplify pain, provide solution",
                best_for=["Operations", "Sales", "Known pain points"],
                avg_word_count=120,
                tone_style="consultative",
                example_flow="You're facing X → This causes Y problems → Here's how to fix it"
            ),
            
            "story_based": EmailFramework(
                name="story_based",
                structure=["hook", "similar_story", "challenge", "solution", "result", "relevance", "cta"],
                description="Use narrative to show similar company success",
                best_for=["Founders", "Marketing", "Startups", "Seed/Series A"],
                avg_word_count=135,
                tone_style="conversational",
                example_flow="Company like yours had X problem → Did Y → Got Z results → Sound familiar?"
            ),
            
            "question_hook": EmailFramework(
                name="question_hook",
                structure=["question", "context", "insight", "solution", "proof", "cta"],
                description="Start with provocative question",
                best_for=["Tech", "Product", "Innovation-focused"],
                avg_word_count=105,
                tone_style="curious",
                example_flow="Are you doing X? → Most companies struggle with Y → Here's a better way"
            ),
            
            "data_driven": EmailFramework(
                name="data_driven",
                structure=["hook", "statistic", "implication", "solution", "proof_metric", "cta"],
                description="Lead with relevant data/benchmarks",
                best_for=["Analytics roles", "Technical", "B2B SaaS"],
                avg_word_count=100,
                tone_style="factual",
                example_flow="X% of companies your size struggle with Y → Here's the solution"
            ),
            
            "peer_comparison": EmailFramework(
                name="peer_comparison",
                structure=["hook", "peer_action", "why_it_matters", "opportunity", "proof", "cta"],
                description="Show what competitors/peers are doing",
                best_for=["Competitive markets", "Fast-moving industries"],
                avg_word_count=115,
                tone_style="urgent",
                example_flow="3 companies in your space adopted X → You might be falling behind → Here's how to catch up"
            ),
            
            "direct_value": EmailFramework(
                name="direct_value",
                structure=["hook", "value_prop", "how", "proof", "cta"],
                description="Get straight to the value proposition",
                best_for=["Busy executives", "Time-constrained"],
                avg_word_count=85,
                tone_style="direct",
                example_flow="I can help you achieve X → By doing Y → Proven with Z results"
            ),
            
            "trend_timely": EmailFramework(
                name="trend_timely",
                structure=["hook", "industry_trend", "impact_on_them", "solution", "proof", "cta"],
                description="Leverage current industry trends",
                best_for=["Forward-thinking", "Innovation-focused"],
                avg_word_count=120,
                tone_style="thought_leadership",
                example_flow="Industry is shifting toward X → This affects you by Y → Here's how to adapt"
            ),
            
            "complement_tech": EmailFramework(
                name="complement_tech",
                structure=["hook", "their_tech", "gap_identified", "complement", "integration", "cta"],
                description="Position as complement to existing tools",
                best_for=["Tech-heavy companies", "Known tech stack"],
                avg_word_count=110,
                tone_style="technical",
                example_flow="You use Tool X → But it doesn't do Y → We fill that gap → Works with your stack"
            ),
            
            "mutual_connection": EmailFramework(
                name="mutual_connection",
                structure=["hook", "shared_context", "relevance", "value", "proof", "cta"],
                description="Leverage shared context or community",
                best_for=["Warm-ish leads", "Shared networks"],
                avg_word_count=100,
                tone_style="friendly",
                example_flow="We're both in X community → Thought this might be relevant → Here's why"
            ),
            
            "industry_specific": EmailFramework(
                name="industry_specific",
                structure=["hook", "industry_challenge", "position", "solution", "proof", "cta"],
                description="Address industry-specific challenges",
                best_for=["Niche industries", "Specialized verticals"],
                avg_word_count=115,
                tone_style="specialized",
                example_flow="FinTech/HealthTech/etc. faces X unique challenge → We specialize in solving it"
            ),
            
            "ultra_brief": EmailFramework(
                name="ultra_brief",
                structure=["hook", "value", "cta"],
                description="Maximum brevity for very busy people",
                best_for=["C-Level", "VP+", "Very senior"],
                avg_word_count=60,
                tone_style="executive",
                example_flow="Saw your Series B. Can help with X. 10min call?"
            ),
            
            "before_after": EmailFramework(
                name="before_after",
                structure=["hook", "before_state", "transformation", "after_state", "how", "cta"],
                description="Paint picture of transformation",
                best_for=["Visual thinkers", "Marketing", "Brand-focused"],
                avg_word_count=125,
                tone_style="narrative",
                example_flow="Picture this: [current pain] → After [solution] → [desired state] → Sound good?"
            ),
            
            "education_first": EmailFramework(
                name="education_first",
                structure=["hook", "insight", "teach_something", "application", "proof", "cta"],
                description="Provide value upfront through education",
                best_for=["Content-driven buyers", "Technical audiences"],
                avg_word_count=140,
                tone_style="educational",
                example_flow="Here's something most companies don't know about X → Here's how to apply it"
            ),
            
            "challenge_assumption": EmailFramework(
                name="challenge_assumption",
                structure=["hook", "common_belief", "why_wrong", "better_approach", "proof", "cta"],
                description="Challenge conventional thinking",
                best_for=["Innovators", "Disruptors", "Tech-forward"],
                avg_word_count=115,
                tone_style="provocative",
                example_flow="Most people think X → But actually Y → Here's proof → Want to discuss?"
            )
        }
    
    def select_framework(
        self, 
        lead: Dict, 
        apollo_insights: Dict, 
        web_insights: Dict,
        hook_data: Dict
    ) -> EmailFramework:
        """
        Select best framework based on lead characteristics and available data.
        
        Selection logic:
        1. Rule-based filtering (exclude poor fits)
        2. Scoring remaining frameworks
        3. Weighted random selection from top 3
        """
        # Get lead characteristics
        seniority = lead.get('seniority', '').lower()
        department = lead.get('department', '').lower()
        employee_count = apollo_insights.get('growth_signals', {}).get('employee_count', 0)
        has_tech_stack = len(apollo_insights.get('engagement_signals', {}).get('primary_tools', [])) > 3
        funding_stage = apollo_insights.get('funding_insights', {}).get('stage', '')
        hook_score = hook_data.get('score', 0)
        
        scored_frameworks = []
        
        for name, framework in self.frameworks.items():
            score = self.performance_weights.get(name, 1.0) * 50  # Base score from performance
            
            # Rule-based scoring
            score += self._score_seniority_fit(name, seniority)
            score += self._score_department_fit(name, department)
            score += self._score_company_size_fit(name, employee_count)
            score += self._score_data_richness_fit(name, apollo_insights, web_insights)
            score += self._score_hook_fit(name, hook_data)
            
            scored_frameworks.append({
                'framework': framework,
                'score': score,
                'name': name
            })
        
        # Sort by score
        scored_frameworks.sort(key=lambda x: x['score'], reverse=True)
        
        # Weighted random selection from top 3 (adds variety)
        top_3 = scored_frameworks[:3]
        weights = [f['score'] for f in top_3]
        
        selected = random.choices(top_3, weights=weights, k=1)[0]

        print(f"[FRAMEWORK] Selected: {selected['name']} (score: {selected['score']:.0f})")
        print(f"   Top candidates: {', '.join([f['name'] for f in top_3])}")

        # Generate selection reasoning
        reasoning = self._generate_selection_reasoning(
            selected,
            top_3,
            seniority,
            department,
            employee_count,
            hook_data,
            lead
        )

        return {
            'framework': selected['framework'],
            'selection_reasoning': reasoning
        }
    
    def _score_seniority_fit(self, framework_name: str, seniority: str) -> float:
        """Score framework fit based on seniority level."""
        score = 0
        
        if 'c-level' in seniority or 'ceo' in seniority or 'founder' in seniority:
            if framework_name == 'ultra_brief':
                score += 30
            elif framework_name == 'direct_value':
                score += 20
            elif framework_name == 'story_based':
                score += 15
            elif framework_name in ['education_first', 'before_after']:
                score -= 10  # Too wordy for executives
        
        elif 'vp' in seniority or 'director' in seniority:
            if framework_name in ['direct_value', 'data_driven', 'insight_first']:
                score += 15
        
        elif 'manager' in seniority:
            if framework_name in ['problem_agitate', 'data_driven']:
                score += 10
        
        return score
    
    def _score_department_fit(self, framework_name: str, department: str) -> float:
        """Score framework fit based on department."""
        score = 0
        
        if 'engineering' in department or 'tech' in department:
            if framework_name in ['data_driven', 'complement_tech', 'question_hook']:
                score += 15
            elif framework_name == 'story_based':
                score -= 5
        
        elif 'marketing' in department:
            if framework_name in ['story_based', 'before_after', 'trend_timely']:
                score += 15
        
        elif 'sales' in department or 'revenue' in department:
            if framework_name in ['problem_agitate', 'direct_value', 'peer_comparison']:
                score += 15
        
        elif 'operations' in department:
            if framework_name in ['problem_agitate', 'data_driven', 'direct_value']:
                score += 15
        
        return score
    
    def _score_company_size_fit(self, framework_name: str, employee_count: int) -> float:
        """Score framework fit based on company size."""
        score = 0
        
        if employee_count < 25:  # Startup
            if framework_name in ['story_based', 'direct_value']:
                score += 10
        elif employee_count < 100:  # Growth stage
            if framework_name in ['problem_agitate', 'peer_comparison']:
                score += 10
        else:  # Enterprise
            if framework_name in ['ultra_brief', 'industry_specific']:
                score += 10
        
        return score
    
    def _score_data_richness_fit(self, framework_name: str, apollo: Dict, web: Dict) -> float:
        """Score based on available data quality."""
        score = 0
        
        # Check data richness
        has_funding = bool(apollo.get('funding_insights', {}).get('stage'))
        has_tech_stack = len(apollo.get('engagement_signals', {}).get('primary_tools', [])) > 2
        has_web_events = len(web.get('recent_events', [])) > 0
        
        data_richness = sum([has_funding, has_tech_stack, has_web_events])
        
        # Frameworks that need rich data
        if framework_name in ['insight_first', 'complement_tech', 'trend_timely']:
            if data_richness >= 2:
                score += 15
            else:
                score -= 10
        
        # Frameworks that work with limited data
        elif framework_name in ['direct_value', 'ultra_brief', 'question_hook']:
            if data_richness < 2:
                score += 10
        
        return score
    
    def _score_hook_fit(self, framework_name: str, hook_data: Dict) -> float:
        """Score based on hook quality and type."""
        score = 0
        
        hook_source = hook_data.get('source', '')
        hook_tier = hook_data.get('tier', '')
        
        # High-quality hooks can support complex frameworks
        if hook_tier in ['platinum', 'gold']:
            if framework_name in ['insight_first', 'story_based']:
                score += 10
        
        # Funding hooks work well with certain frameworks
        if hook_source == 'funding':
            if framework_name in ['trend_timely', 'story_based', 'ultra_brief']:
                score += 10
        
        # Tech stack hooks
        elif hook_source == 'tech_stack':
            if framework_name == 'complement_tech':
                score += 20
        
        return score

    def _generate_selection_reasoning(
        self,
        selected: Dict,
        top_3: List[Dict],
        seniority: str,
        department: str,
        employee_count: int,
        hook_data: Dict,
        lead: Dict
    ) -> Dict:
        """
        Generate human-readable reasoning for why this framework was selected.

        Returns:
            Dict with 'why_chosen' and 'top_scoring_factors'
        """
        framework_name = selected['name']
        framework = selected['framework']
        reasoning_parts = []

        # Seniority-based reasoning
        if 'c-level' in seniority or 'ceo' in seniority or 'founder' in seniority:
            if framework_name == 'ultra_brief':
                reasoning_parts.append("Ultra-brief format for C-level time constraints")
            elif framework_name == 'direct_value':
                reasoning_parts.append("Direct value proposition for executive decision-making")

        elif 'vp' in seniority or 'director' in seniority:
            if framework_name in ['problem_agitate', 'insight_first']:
                reasoning_parts.append("Problem-focused approach for VP-level strategic thinking")
            elif framework_name == 'data_driven':
                reasoning_parts.append("Data-driven format for director-level analytical mindset")

        elif 'manager' in seniority:
            if framework_name in ['problem_agitate', 'data_driven']:
                reasoning_parts.append("Tactical problem-solving focus for manager-level challenges")

        # Department-based reasoning
        if 'sales' in department or 'revenue' in department:
            if framework_name in ['data_driven', 'before_after']:
                reasoning_parts.append("Results-oriented messaging for sales leaders")

        # Company size reasoning
        if employee_count > 0:
            if employee_count < 50 and framework_name in ['story_based', 'founder_story']:
                reasoning_parts.append("Story-driven approach for early-stage company")
            elif 50 <= employee_count < 200 and framework_name in ['problem_agitate', 'insight_first']:
                reasoning_parts.append("Scaling challenges focus for growth-stage company")
            elif employee_count >= 200 and framework_name in ['ultra_brief', 'data_driven']:
                reasoning_parts.append("Efficiency-focused format for established company")

        # Hook alignment reasoning
        hook_tier = hook_data.get('tier', '')
        hook_source = hook_data.get('source', '')

        if hook_tier == 'tier_1' and hook_source == 'funding':
            if framework_name in ['trend_timely', 'story_based']:
                reasoning_parts.append("Timely framework capitalizes on funding momentum")

        elif hook_source == 'hiring' and framework_name == 'problem_agitate':
            reasoning_parts.append("Problem-agitate fits hiring/scaling pain points")

        # Tone guidance
        tone_guidance = f"Maintain {framework.tone_style} tone throughout"

        # Build final reasoning
        if not reasoning_parts:
            reasoning_parts.append(f"{framework_name.replace('_', ' ').title()} framework best matches lead profile")

        why_chosen = '; '.join(reasoning_parts[:3])  # Max 3 reasons

        # Top scoring factors (alternatives considered)
        alternatives = [f"{f['name'].replace('_', ' ').title()} (score: {f['score']:.0f})" for f in top_3[1:]]

        return {
            'why_chosen': why_chosen,
            'tone_guidance': tone_guidance,
            'alternatives_considered': alternatives
        }

    def generate_email_from_framework(
        self,
        framework: EmailFramework,
        lead: Dict,
        hook_data: Dict,
        apollo_insights: Dict,
        web_insights: Dict,
        case_study: Dict,
        value_prop: str
    ) -> Dict[str, str]:
        """
        Generate email content following the framework structure.
        
        Returns dict with:
            - subject: str
            - body: str
            - framework_name: str
            - word_count: int
        """
        
        # This would call LLM with framework-specific prompt
        # For now, returning structure
        
        sections = {}
        
        for section in framework.structure:
            if section == "hook":
                sections["hook"] = hook_data['text']
            elif section == "solution":
                sections["solution"] = value_prop
            elif section == "proof":
                sections["proof"] = self._format_proof(case_study)
            elif section == "cta":
                sections["cta"] = self._generate_cta(framework.tone_style)
            # ... other sections
        
        # Combine sections according to framework
        body = self._assemble_email(sections, framework)
        
        # Generate subject line
        subject = self._generate_subject(lead, hook_data, framework)
        
        return {
            'subject': subject,
            'body': body,
            'framework_name': framework.name,
            'word_count': len(body.split()),
            'tone_style': framework.tone_style
        }
    
    def _format_proof(self, case_study: Dict) -> str:
        """Format proof/case study section."""
        # Multiple formats to choose from
        formats = [
            f"Recently helped a {case_study['company_type']} improve {case_study['key_metric']} by {case_study['improvement']}",
            f"Similar company went from {case_study['before']} to {case_study['after']} in {case_study['timeframe']}",
            f"{case_study['company_type']} saw {case_study['result']} using this approach"
        ]
        return random.choice(formats)
    
    def _generate_cta(self, tone_style: str) -> str:
        """Generate CTA matching tone style."""
        ctas = {
            "executive": [
                "Worth a quick call?",
                "10 minutes next week?",
                "Should we discuss?"
            ],
            "conversational": [
                "Want to explore this together?",
                "Worth a chat?",
                "Should I send over more details or jump on a call?"
            ],
            "direct": [
                "Let's set up a brief call.",
                "Can I walk you through this?",
                "Free for 15 minutes this week?"
            ]
        }
        
        options = ctas.get(tone_style, ctas["conversational"])
        return random.choice(options)
    
    def _generate_subject(self, lead: Dict, hook_data: Dict, framework: EmailFramework) -> str:
        """Generate subject line appropriate for framework."""
        
        company = lead.get('company_name', '')
        first_name = lead.get('first_name', '')
        hook_source = hook_data.get('source', '')
        
        templates = [
            f"Quick question about {company}'s outreach",
            f"{first_name}, thought this might help",
            f"Idea for {company}",
            f"{company} + automated prospecting",
            f"Saw {company}'s {hook_source}",
            f"Regarding {company}'s growth",
            f"{first_name} - worth discussing?",
            f"About {company}'s sales process"
        ]
        
        return random.choice(templates)
    
    def _assemble_email(self, sections: Dict, framework: EmailFramework) -> str:
        """Assemble email body from sections according to framework."""
        # This is simplified - actual version would use LLM with framework prompts
        
        body_parts = []
        for section_name in framework.structure:
            if section_name in sections:
                body_parts.append(sections[section_name])
        
        return "\n\n".join(body_parts)
    
    def update_framework_performance(self, framework_name: str, performance_score: float):
        """Update framework weights based on performance."""
        current_weight = self.performance_weights.get(framework_name, 1.0)
        # Gradual adjustment
        new_weight = current_weight * 0.9 + performance_score * 0.1
        self.performance_weights[framework_name] = new_weight
        
        print(f"[FRAMEWORK PERF] {framework_name}: {current_weight:.2f} → {new_weight:.2f}")


# Usage example
if __name__ == "__main__":
    manager = EmailFrameworkManager()
    
    # Example lead
    lead = {
        'company_name': 'TechCorp',
        'first_name': 'Sarah',
        'seniority': 'VP',
        'department': 'Sales'
    }
    
    apollo_insights = {
        'funding_insights': {'stage': 'Series A'},
        'growth_signals': {'employee_count': 45},
        'engagement_signals': {'primary_tools': ['Salesforce', 'Outreach', 'LinkedIn']}
    }
    
    web_insights = {
        'recent_events': [{'type': 'hiring_surge'}]
    }
    
    hook_data = {
        'text': 'Noticed you raised $5M in Series A funding',
        'score': 75,
        'tier': 'gold',
        'source': 'funding'
    }
    
    framework = manager.select_framework(lead, apollo_insights, web_insights, hook_data)
    print(f"\nSelected Framework: {framework.name}")
    print(f"Description: {framework.description}")
    print(f"Structure: {' → '.join(framework.structure)}")
    print(f"Best for: {', '.join(framework.best_for)}")
