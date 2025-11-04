"""
PersonalizationContextBuilder - Synthesizes research data into rich personalization context.

Bridges the gap between data collection (Apollo, web research, hooks) and email generation
by structuring insights into actionable personalization elements.
"""

from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta


class PersonalizationContextBuilder:
    """
    Transforms raw research data into structured personalization context.

    Takes multiple data sources and creates a unified context object that guides
    LLM to write deeply personalized emails using ALL available research.
    """

    def build_context(
        self,
        lead: Dict,
        apollo_insights: Dict,
        web_insights: Dict,
        hook_result: Dict,
        framework_selection: Dict,
        case_study_match: Optional[Dict]
    ) -> Dict:
        """
        Master method that orchestrates all context building.

        Args:
            lead: Raw lead data from CSV
            apollo_insights: Structured insights from Apollo export
            web_insights: Web research results (events, hiring, content)
            hook_result: Generated hook with tier, score, source
            framework_selection: Selected framework with reasoning
            case_study_match: Matched case study with relevance data

        Returns:
            Dict with 7 structured context sections for email personalization
        """
        return {
            'company_narrative': self._build_company_narrative(
                apollo_insights, web_insights
            ),
            'timing_signals': self._extract_timing_signals(
                apollo_insights, web_insights, hook_result
            ),
            'pain_indicators': self._identify_pain_indicators(
                apollo_insights, lead, web_insights
            ),
            'credibility_builders': self._generate_credibility_builders(
                apollo_insights, web_insights, lead
            ),
            'secondary_hooks': self._find_secondary_hooks(
                apollo_insights, web_insights, hook_result
            ),
            'framework_reasoning': self._extract_framework_reasoning(
                framework_selection
            ),
            'case_study_relevance': self._extract_case_study_relevance(
                case_study_match
            )
        }

    def _build_company_narrative(
        self,
        apollo_insights: Dict,
        web_insights: Dict
    ) -> Dict:
        """
        Weave funding, growth, events into cohesive company story.

        Returns:
            Dict with current_stage, growth_trajectory, strategic_focus, maturity_level
        """
        # Extract growth signals
        growth_signals = apollo_insights.get('growth_signals', {})
        employee_count = growth_signals.get('employee_count', 0)
        growth_stage = growth_signals.get('growth_stage', 'unknown')

        # Extract funding signals
        funding = apollo_insights.get('funding_insights', {})
        funding_stage = funding.get('funding_stage', '')
        total_funding = funding.get('total_funding', 0)
        latest_funding_date = funding.get('latest_funding_date', '')

        # Build current stage description
        current_stage_parts = []
        if funding_stage:
            current_stage_parts.append(funding_stage)
        if employee_count > 0:
            current_stage_parts.append(f"{employee_count} employees")
        if total_funding > 0:
            current_stage_parts.append(f"${total_funding}M raised")
        if latest_funding_date:
            recency = self._calculate_recency(latest_funding_date)
            if recency:
                current_stage_parts.append(recency)

        current_stage = ', '.join(current_stage_parts) if current_stage_parts else "Growing company"

        # Build growth trajectory
        hiring_signals = web_insights.get('hiring_signals', {})
        open_roles = hiring_signals.get('open_roles_count', 0)
        recent_hires = hiring_signals.get('recent_hires_count', 0)

        trajectory_parts = []
        if growth_stage != 'unknown':
            trajectory_parts.append(f"{growth_stage.replace('_', ' ').title()} stage")
        if open_roles > 0:
            trajectory_parts.append(f"{open_roles} open roles")
        if recent_hires > 0:
            trajectory_parts.append(f"{recent_hires} recent hires")

        growth_trajectory = ', '.join(trajectory_parts) if trajectory_parts else "Active hiring"

        # Determine strategic focus from recent events
        recent_events = web_insights.get('recent_events', [])
        strategic_focus = self._determine_strategic_focus(
            recent_events, funding, hiring_signals, growth_stage
        )

        # Map to maturity level
        maturity_level = self._determine_maturity_level(
            employee_count, funding_stage, growth_stage
        )

        return {
            'current_stage': current_stage,
            'growth_trajectory': growth_trajectory,
            'strategic_focus': strategic_focus,
            'maturity_level': maturity_level
        }

    def _extract_timing_signals(
        self,
        apollo_insights: Dict,
        web_insights: Dict,
        hook_result: Dict
    ) -> Dict:
        """
        Identify why NOW matters for outreach - creates urgency.

        Returns:
            Dict with primary_trigger, urgency_indicators, why_now_matters
        """
        # Primary trigger comes from hook source
        primary_trigger = hook_result.get('text', 'Recent company activity')
        hook_source = hook_result.get('source', '')

        # Collect urgency indicators
        urgency_indicators = []

        # Funding recency
        funding = apollo_insights.get('funding_insights', {})
        if funding.get('funding_recency', '') in ['recent', 'very_recent']:
            latest_date = funding.get('latest_funding_date', '')
            if latest_date:
                recency = self._calculate_recency(latest_date)
                if recency:
                    urgency_indicators.append(f"Fresh funding ({recency})")

        # Hiring surge
        hiring = web_insights.get('hiring_signals', {})
        open_roles = hiring.get('open_roles_count', 0)
        if open_roles >= 5:
            key_roles = hiring.get('key_roles', [])
            if any('SDR' in role or 'Sales' in role for role in key_roles[:3]):
                urgency_indicators.append(f"Hiring surge ({open_roles} open roles including sales)")
            else:
                urgency_indicators.append(f"Rapid expansion ({open_roles} open roles)")

        # Recent events
        recent_events = web_insights.get('recent_events', [])
        for event in recent_events[:2]:
            event_type = event.get('type', '')
            if event_type in ['product_launch', 'expansion', 'partnership']:
                title = event.get('title', '')
                if title:
                    urgency_indicators.append(f"{event_type.replace('_', ' ').title()}: {title[:50]}")

        # Build "why now matters" reasoning
        why_now_matters = self._generate_why_now_reasoning(
            hook_source, funding, hiring, recent_events
        )

        return {
            'primary_trigger': primary_trigger,
            'urgency_indicators': urgency_indicators[:4],  # Max 4 for brevity
            'why_now_matters': why_now_matters
        }

    def _identify_pain_indicators(
        self,
        apollo_insights: Dict,
        lead: Dict,
        web_insights: Dict
    ) -> Dict:
        """
        Map data signals to specific, likely business challenges.
        PRIORITY: Web events and hiring signals over tech stack.

        Returns:
            Dict with likely_challenges and data_sources
        """
        challenges = []
        data_sources = []

        # Web events reveal strategic priorities and challenges
        recent_events = web_insights.get('recent_events', [])
        for event in recent_events[:3]:
            event_type = event.get('type', '')
            title = event.get('title', '')

            if event_type == 'product_launch':
                challenges.append(f"New product launch needs immediate pipeline generation")
                data_sources.append("web_events")
            elif event_type == 'expansion':
                challenges.append("Market expansion requires localized outbound strategy")
                data_sources.append("web_events")
            elif event_type == 'partnership':
                challenges.append("Partnership momentum needs sales follow-through")
                data_sources.append("web_events")
            elif event_type == 'funding':
                challenges.append("Fresh funding creates urgency to prove growth metrics")
                data_sources.append("web_events")

        # Hiring patterns indicate scaling challenges
        hiring = web_insights.get('hiring_signals', {})
        open_roles = hiring.get('open_roles_count', 0)
        key_roles = hiring.get('key_roles', [])

        if open_roles >= 5:
            sdr_count = sum(1 for role in key_roles if 'SDR' in role or 'BDR' in role)
            ae_count = sum(1 for role in key_roles if 'AE' in role or 'Account Executive' in role)

            if sdr_count >= 2:
                challenges.append(f"{sdr_count} new SDRs need to be productive quickly - can't wait months to ramp")
                data_sources.append("hiring_signals")
            elif ae_count >= 2:
                challenges.append(f"{ae_count} AEs need qualified pipeline to hit their numbers")
                data_sources.append("hiring_signals")
            elif open_roles >= 8:
                challenges.append(f"Rapid scaling ({open_roles} roles) means existing processes won't keep up")
                data_sources.append("hiring_signals")

        # Growth stage pain points (secondary priority)
        growth_signals = apollo_insights.get('growth_signals', {})
        employee_count = growth_signals.get('employee_count', 0)
        growth_stage = growth_signals.get('growth_stage', '')

        if growth_stage == 'early_stage' and employee_count < 50 and len(challenges) < 3:
            challenges.append("Founder-led sales hitting ceiling as team scales")
            data_sources.append("growth_stage")

        # Funding creates pressure (if not already captured from events)
        funding = apollo_insights.get('funding_insights', {})
        if funding.get('funding_recency') in ['recent', 'very_recent'] and len(challenges) < 3:
            challenges.append("Post-funding pressure to demonstrate ROI and hit milestones")
            data_sources.append("funding_recency")

        # Role-specific pains
        title = lead.get('title', '').lower()
        if 'vp' in title or 'head' in title or 'director' in title:
            if 'sales' in title or 'revenue' in title and len(challenges) < 4:
                challenges.append("Leadership pressure for predictable pipeline and revenue growth")
                data_sources.append("contact_role")

        return {
            'likely_challenges': challenges[:4],  # Max 4 challenges
            'data_sources': list(set(data_sources))
        }

    def _generate_credibility_builders(
        self,
        apollo_insights: Dict,
        web_insights: Dict,
        lead: Dict
    ) -> Dict:
        """
        Generate specific observations that prove deep research and understanding.
        PRIORITY: Web events and hiring signals, minimal tech stack.

        Returns:
            Dict with show_understanding and relevant_benchmarks
        """
        observations = []

        # Recent events show strategic priorities (TOP PRIORITY)
        recent_events = web_insights.get('recent_events', [])
        for event in recent_events[:3]:
            event_type = event.get('type', '')
            title = event.get('title', '')[:60]  # Truncate long titles
            date = event.get('date', '')

            if event_type == 'product_launch' and title:
                recency = self._calculate_recency(date) if date else 'Recently'
                observations.append(f"'{title}' launch ({recency}) needs buyer attention now")
            elif event_type == 'expansion' and title:
                observations.append(f"{title} shows you're entering new markets - pipeline challenge")
            elif event_type == 'partnership' and title:
                observations.append(f"Partnership with {title} creates co-selling opportunity")
            elif event_type == 'funding' and title:
                observations.append(f"{title} means investor pressure for growth metrics")

        # Hiring pattern observations (SECONDARY PRIORITY)
        hiring = web_insights.get('hiring_signals', {})
        key_roles = hiring.get('key_roles', [])
        open_roles = hiring.get('open_roles_count', 0)

        sdr_roles = [r for r in key_roles if 'SDR' in r or 'BDR' in r]
        if len(sdr_roles) >= 2 and len(observations) < 4:
            observations.append(f"{len(sdr_roles)} SDR openings means you need qualified pipeline, fast")

        ae_roles = [r for r in key_roles if 'Account Executive' in r or 'AE' in r]
        if len(ae_roles) >= 2 and len(observations) < 4:
            observations.append(f"{len(ae_roles)} AE hires need consistent pipeline to hit quota")

        # Content signals (if space available)
        content = web_insights.get('content_signals', {})
        blog_count = content.get('recent_blog_posts_count', 0)
        if blog_count >= 5 and len(observations) < 4:
            observations.append(f"Active blog ({blog_count} recent posts) shows content-driven approach")

        # Growth stage benchmarks
        growth_signals = apollo_insights.get('growth_signals', {})
        employee_count = growth_signals.get('employee_count', 0)

        benchmarks = ""
        if 20 <= employee_count < 50:
            benchmarks = "At 20-50 people, manual prospecting typically breaks - need automation"
        elif 50 <= employee_count < 200:
            benchmarks = "At your size, top performers use AI agents to multiply SDR productivity 3-5x"
        elif employee_count >= 200:
            benchmarks = "At scale, AI-powered research is the only way to maintain personalization"

        return {
            'show_understanding': observations[:4],  # Max 4 observations
            'relevant_benchmarks': benchmarks
        }

    def _find_secondary_hooks(
        self,
        apollo_insights: Dict,
        web_insights: Dict,
        hook_result: Dict
    ) -> List[str]:
        """
        Find 3-5 additional personalization angles beyond the primary hook.
        PRIORITY: Web events, hiring signals, content activity.

        Returns:
            List of secondary hook strings
        """
        secondary_hooks = []
        primary_source = hook_result.get('source', '')

        # Recent events (TOP PRIORITY - if not primary hook)
        recent_events = web_insights.get('recent_events', [])
        for event in recent_events[:3]:
            event_type = event.get('type', '')
            title = event.get('title', '')
            date = event.get('date', '')

            # Skip if this is the primary hook source
            if event_type == primary_source or 'event' in primary_source:
                continue

            if event_type == 'product_launch' and title:
                recency = self._calculate_recency(date) if date else 'recent'
                secondary_hooks.append(f"{title} ({recency}) needs go-to-market push")
            elif event_type == 'expansion':
                secondary_hooks.append(f"Market expansion = need for local pipeline generation")
            elif event_type == 'partnership':
                secondary_hooks.append(f"Partnership opportunity needs sales activation")
            elif event_type == 'funding':
                secondary_hooks.append(f"Funding announcement creates inbound interest window")

        # Hiring signals (if not primary hook)
        if primary_source != 'hiring' and len(secondary_hooks) < 5:
            hiring = web_insights.get('hiring_signals', {})
            open_roles = hiring.get('open_roles_count', 0)
            recent_hires = hiring.get('recent_hires_count', 0)

            if recent_hires >= 10:
                secondary_hooks.append(f"{recent_hires} new hires = onboarding bottleneck and ramping challenge")
            elif open_roles >= 8:
                secondary_hooks.append(f"{open_roles} open roles = urgent need to scale processes")

        # Content activity (web signal)
        if len(secondary_hooks) < 5:
            content = web_insights.get('content_signals', {})
            blog_count = content.get('recent_blog_posts_count', 0)
            popular_topics = content.get('popular_topics', [])

            if blog_count >= 5:
                if popular_topics:
                    secondary_hooks.append(f"Content focus on {popular_topics[0]} shows demand gen investment")
                else:
                    secondary_hooks.append(f"{blog_count} recent blog posts = active demand generation")

        # Growth stage implications (only if space available)
        if len(secondary_hooks) < 5:
            growth = apollo_insights.get('growth_signals', {})
            employee_count = growth.get('employee_count', 0)
            growth_stage = growth.get('growth_stage', '')

            if 30 <= employee_count <= 50:
                secondary_hooks.append("At 30-50 people, manual research doesn't scale - AI agent solves this")
            elif growth_stage == 'growth_stage':
                secondary_hooks.append("Growth phase = automation needed to maintain quality at scale")

        # Funding signals (only if not covered and space available)
        if primary_source != 'funding' and len(secondary_hooks) < 5:
            funding = apollo_insights.get('funding_insights', {})
            if funding.get('funding_recency') in ['recent', 'very_recent']:
                stage = funding.get('funding_stage', '')
                if stage:
                    secondary_hooks.append(f"{stage} creates pressure to prove scalable GTM motion")

        return secondary_hooks[:5]  # Max 5 secondary hooks

    def _extract_framework_reasoning(
        self,
        framework_selection: Dict
    ) -> Dict:
        """
        Extract why this framework was chosen and tone guidance.

        Returns:
            Dict with framework_chosen, why_chosen, tone_guidance
        """
        if not framework_selection or 'framework' not in framework_selection:
            return {
                'framework_chosen': 'unknown',
                'why_chosen': 'Best fit for lead profile',
                'tone_guidance': 'Professional and consultative'
            }

        framework = framework_selection['framework']
        reasoning = framework_selection.get('selection_reasoning', {})

        return {
            'framework_chosen': framework.name,
            'why_chosen': reasoning.get('why_chosen', 'Best fit for lead profile'),
            'tone_guidance': framework.tone_style
        }

    def _extract_case_study_relevance(
        self,
        case_study_match: Optional[Dict]
    ) -> Dict:
        """
        Extract why case study is relevant and specific parallels.

        Returns:
            Dict with why_this_matches, specific_parallels, relevance_score
        """
        if not case_study_match:
            return {
                'why_this_matches': 'Similar company profile and challenges',
                'specific_parallels': ['Industry alignment', 'Growth stage'],
                'relevance_score': 0
            }

        match_reasons = case_study_match.get('match_reasons', [])
        relevance_score = case_study_match.get('relevance_score', 0)

        # Build "why this matches" statement
        why_matches = ', '.join(match_reasons[:3]) if match_reasons else 'Similar profile'

        # Extract specific parallels
        parallels = match_reasons if match_reasons else ['Similar challenges']

        return {
            'why_this_matches': why_matches,
            'specific_parallels': parallels[:4],  # Max 4 parallels
            'relevance_score': relevance_score
        }

    # Helper methods

    def _calculate_recency(self, date_str: str) -> str:
        """Calculate how recent a date is and return human-readable string."""
        if not date_str:
            return ""

        try:
            # Handle various date formats
            for fmt in ['%Y-%m-%d', '%Y/%m/%d', '%m/%d/%Y', '%Y-%m-%dT%H:%M:%S']:
                try:
                    event_date = datetime.strptime(date_str.split('T')[0], fmt.split('T')[0])
                    break
                except ValueError:
                    continue
            else:
                return ""

            days_ago = (datetime.now() - event_date).days

            if days_ago < 30:
                return f"{days_ago} days ago"
            elif days_ago < 90:
                months = days_ago // 30
                return f"{months} month{'s' if months > 1 else ''} ago"
            elif days_ago < 365:
                months = days_ago // 30
                return f"{months} months ago"
            else:
                return ""
        except Exception:
            return ""

    def _determine_strategic_focus(
        self,
        recent_events: List[Dict],
        funding: Dict,
        hiring_signals: Dict,
        growth_stage: str
    ) -> str:
        """Determine current strategic focus from signals."""
        focus_indicators = []

        # Check funding recency
        if funding.get('funding_recency') in ['recent', 'very_recent']:
            focus_indicators.append("Post-funding expansion mode")

        # Check recent events
        for event in recent_events[:2]:
            event_type = event.get('type', '')
            if event_type == 'product_launch':
                focus_indicators.append("Product launch go-to-market")
            elif event_type == 'expansion':
                focus_indicators.append("Geographic expansion")
            elif event_type == 'partnership':
                focus_indicators.append("Partnership-driven growth")

        # Check hiring patterns
        open_roles = hiring_signals.get('open_roles_count', 0)
        if open_roles >= 5:
            focus_indicators.append("Rapid team scaling")

        # Default based on growth stage
        if not focus_indicators:
            if growth_stage == 'early_stage':
                return "Building initial sales motion"
            elif growth_stage == 'growth_stage':
                return "Scaling go-to-market operations"
            else:
                return "Optimizing sales efficiency"

        return ', '.join(focus_indicators[:2])

    def _determine_maturity_level(
        self,
        employee_count: int,
        funding_stage: str,
        growth_stage: str
    ) -> str:
        """Map company signals to maturity level."""
        if employee_count < 20 or funding_stage in ['Seed', 'Pre-Seed']:
            return "early_stage"
        elif employee_count < 100 or funding_stage in ['Series A', 'Series B']:
            return "early_growth_stage"
        elif employee_count < 500 or funding_stage in ['Series C', 'Series D']:
            return "growth_stage"
        else:
            return "mature_stage"

    def _generate_why_now_reasoning(
        self,
        hook_source: str,
        funding: Dict,
        hiring: Dict,
        recent_events: List[Dict]
    ) -> str:
        """Generate reasoning for why NOW is the right time for outreach."""
        reasons = []

        # Funding creates urgency
        if funding.get('funding_recency') in ['recent', 'very_recent']:
            reasons.append("post-funding growth phase")

        # Hiring creates need
        if hiring.get('open_roles_count', 0) >= 5:
            reasons.append("hiring surge creates pipeline pressure")

        # Events create timing
        for event in recent_events[:1]:
            event_type = event.get('type', '')
            if event_type == 'product_launch':
                reasons.append("new product needs buyer attention")
            elif event_type == 'expansion':
                reasons.append("expansion requires pipeline in new markets")

        if not reasons:
            return "Growth stage indicates need for systematic prospecting"

        return ' + '.join(reasons[:2])
