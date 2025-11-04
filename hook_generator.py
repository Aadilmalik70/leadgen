"""
Enhanced Hook Generation System
Eliminates "Limited information available" fallback
Generates specific, high-quality hooks from 15+ data sources
"""

from typing import Optional, Dict, List
import re
from datetime import datetime, timedelta


class HookGenerator:
    """Generate compelling, specific email hooks from lead data."""
    
    def __init__(self):
        self.hook_types = [
            self.try_funding_hook,
            self.try_product_launch_hook,
            self.try_hiring_surge_hook,
            self.try_tech_stack_hook,
            self.try_growth_metrics_hook,
            self.try_market_expansion_hook,
            self.try_partnership_hook,
            self.try_competitive_positioning_hook,
            self.try_leadership_change_hook,
            self.try_content_marketing_hook,
            self.try_customer_win_hook,
            self.try_event_participation_hook,
            self.try_office_expansion_hook,
            self.try_award_recognition_hook,
            self.try_product_pivot_hook
        ]
    
    def generate_hook(self, lead: Dict, apollo_insights: Dict, web_insights: Dict) -> Optional[Dict]:
        """
        Generate best possible hook from available data.
        Returns None if no quality hook can be created (fail fast).
        
        Returns:
            {
                'text': str,
                'score': int (0-100),
                'tier': str ('platinum'/'gold'/'silver'),
                'source': str (which hook type used),
                'signals_used': List[str]
            }
        """
        hooks_found = []
        
        # Try each hook type
        for hook_func in self.hook_types:
            try:
                result = hook_func(lead, apollo_insights, web_insights)
                if result:
                    hooks_found.append(result)
            except Exception as e:
                print(f"Warning: {hook_func.__name__} failed: {str(e)}")
                continue
        
        if not hooks_found:
            return None  # Fail fast - no quality hook available
        
        # Return highest-scoring hook
        best_hook = max(hooks_found, key=lambda x: x['score'])
        
        # Quality gate: reject if score too low
        if best_hook['score'] < 40:
            print(f"⚠️ Best hook score ({best_hook['score']}) below threshold (40)")
            return None
        
        return best_hook
    
    # ========== HOOK TYPE GENERATORS ==========
    
    def try_funding_hook(self, lead: Dict, apollo: Dict, web: Dict) -> Optional[Dict]:
        """Generate hook from recent funding information."""
        funding_data = apollo.get('funding_insights', {})
        
        stage = funding_data.get('stage')
        amount = funding_data.get('formatted_amount')
        recency = funding_data.get('recency')
        
        if not stage or not amount:
            return None
        
        # Check recency (recent funding = better hook)
        score = 60  # Base score
        if recency == 'fresh':
            score += 30
            text = f"Congrats on the {amount} {stage} raise"
        elif recency == 'recent':
            score += 20
            text = f"Saw you raised {amount} in {stage} funding"
        else:
            score += 10
            text = f"With your {amount} {stage} round closed"
        
        # Add growth context
        if 'growth_phase' in funding_data:
            text += f" — {funding_data['growth_phase']} likely a priority now"
            score += 10
        
        return {
            'text': text,
            'score': score,
            'tier': self._classify_tier(score),
            'source': 'funding',
            'signals_used': ['funding_stage', 'funding_amount', 'recency']
        }
    
    def try_product_launch_hook(self, lead: Dict, apollo: Dict, web: Dict) -> Optional[Dict]:
        """Generate hook from product launches or feature releases."""
        events = web.get('recent_events', [])
        
        product_launches = [e for e in events if e.get('type') == 'product_launch']
        if not product_launches:
            return None
        
        latest = product_launches[0]
        product_name = latest.get('product_name')
        feature = latest.get('feature')
        
        if not product_name:
            return None
        
        score = 70  # Product launches are strong hooks
        
        if feature:
            text = f"Saw you launched {product_name} with {feature}"
            score += 15
        else:
            text = f"Noticed the {product_name} launch"
        
        # Add relevance
        text += " — getting in front of the right buyers quickly matters with new offerings"
        
        return {
            'text': text,
            'score': score,
            'tier': self._classify_tier(score),
            'source': 'product_launch',
            'signals_used': ['web_events', 'product_name']
        }
    
    def try_hiring_surge_hook(self, lead: Dict, apollo: Dict, web: Dict) -> Optional[Dict]:
        """Generate hook from hiring activity."""
        hiring = web.get('hiring_signals', {})
        
        open_roles = hiring.get('open_roles_count')
        recent_hires = hiring.get('recent_hires_count')
        key_role = hiring.get('key_role')
        
        if not (open_roles or recent_hires):
            return None
        
        score = 55
        
        if recent_hires and recent_hires > 5:
            text = f"Noticed you've added {recent_hires}+ people recently"
            score += 20
        elif open_roles and open_roles > 10:
            text = f"Saw {open_roles}+ open roles on your careers page"
            score += 15
        elif key_role:
            text = f"Noticed you're hiring for {key_role}"
            score += 25
        else:
            return None
        
        text += " — scaling the team usually means scaling outreach too"
        
        return {
            'text': text,
            'score': score,
            'tier': self._classify_tier(score),
            'source': 'hiring',
            'signals_used': ['hiring_activity']
        }
    
    def try_tech_stack_hook(self, lead: Dict, apollo: Dict, web: Dict) -> Optional[Dict]:
        """Generate hook from technology usage."""
        tech_data = apollo.get('engagement_signals', {})
        
        tools = tech_data.get('primary_tools', [])
        if not tools:
            return None
        
        # Focus on sales/marketing tools (most relevant)
        relevant_tools = [t for t in tools if self._is_sales_marketing_tool(t)]
        
        if not relevant_tools:
            # Use first tool as fallback
            if len(tools) > 0:
                tool = tools[0]
                score = 45
            else:
                return None
        else:
            tool = relevant_tools[0]
            score = 60
        
        text = f"You're using {tool}"
        
        # Add complementary positioning
        if tool.lower() in ['salesforce', 'hubspot', 'outreach']:
            text += " — curious if you're pre-qualifying leads before they hit your sequences"
            score += 15
        elif tool.lower() in ['apollo', 'zoominfo', 'lusha']:
            text += " for data — wondering how you're handling personalized outreach at scale"
            score += 10
        else:
            text += " to drive growth"
        
        return {
            'text': text,
            'score': score,
            'tier': self._classify_tier(score),
            'source': 'tech_stack',
            'signals_used': ['technology_tools']
        }
    
    def try_growth_metrics_hook(self, lead: Dict, apollo: Dict, web: Dict) -> Optional[Dict]:
        """Generate hook from growth indicators."""
        growth = apollo.get('growth_signals', {})
        
        employee_count = growth.get('employee_count')
        growth_stage = growth.get('growth_stage')
        
        if not employee_count:
            return None
        
        score = 50
        
        # Specific employee count ranges with implications
        if 20 <= employee_count <= 50:
            text = f"At {employee_count} people, you're likely hitting that scaling inflection point"
            score += 20
        elif 50 <= employee_count <= 100:
            text = f"With {employee_count}+ employees, outbound probably needs more structure now"
            score += 15
        elif employee_count > 100:
            text = f"At {employee_count}+ people, founder-led sales likely isn't scaling anymore"
            score += 10
        else:
            text = f"As a team of {employee_count}"
        
        return {
            'text': text,
            'score': score,
            'tier': self._classify_tier(score),
            'source': 'growth_metrics',
            'signals_used': ['employee_count', 'growth_stage']
        }
    
    def try_market_expansion_hook(self, lead: Dict, apollo: Dict, web: Dict) -> Optional[Dict]:
        """Generate hook from geographic or market expansion."""
        expansion = web.get('expansion_signals', {})
        
        new_location = expansion.get('new_office_location')
        new_market = expansion.get('new_market')
        
        if new_location:
            score = 65
            text = f"Saw you're expanding to {new_location}"
        elif new_market:
            score = 60
            text = f"Noticed the move into {new_market}"
        else:
            return None
        
        text += " — new markets usually need targeted outreach"
        
        return {
            'text': text,
            'score': score,
            'tier': self._classify_tier(score),
            'source': 'expansion',
            'signals_used': ['geographic_expansion']
        }
    
    def try_partnership_hook(self, lead: Dict, apollo: Dict, web: Dict) -> Optional[Dict]:
        """Generate hook from partnership announcements."""
        partnerships = web.get('partnerships', [])
        
        if not partnerships:
            return None
        
        latest = partnerships[0]
        partner_name = latest.get('partner_name')
        
        if not partner_name:
            return None
        
        score = 70
        text = f"Saw the partnership with {partner_name}"
        
        partnership_type = latest.get('type')
        if partnership_type:
            text += f" on {partnership_type}"
            score += 10
        
        return {
            'text': text,
            'score': score,
            'tier': self._classify_tier(score),
            'source': 'partnership',
            'signals_used': ['partnership_announcement']
        }
    
    def try_competitive_positioning_hook(self, lead: Dict, apollo: Dict, web: Dict) -> Optional[Dict]:
        """Generate hook from competitive context."""
        industry = apollo.get('firmographic_context', {}).get('industry')
        competitors = web.get('competitors', [])
        
        if not industry or not competitors:
            return None
        
        score = 55
        text = f"Following the competitive landscape in {industry}"
        
        # Add specific competitor context if available
        if len(competitors) > 0:
            top_competitor = competitors[0]
            text += f" — especially watching how {top_competitor} is positioning"
            score += 15
        
        return {
            'text': text,
            'score': score,
            'tier': self._classify_tier(score),
            'source': 'competitive',
            'signals_used': ['industry', 'competitors']
        }
    
    def try_leadership_change_hook(self, lead: Dict, apollo: Dict, web: Dict) -> Optional[Dict]:
        """Generate hook from leadership changes."""
        leadership = web.get('leadership_changes', [])
        
        if not leadership:
            return None
        
        change = leadership[0]
        role = change.get('role')
        person = change.get('person')
        
        if role and person:
            score = 75
            text = f"Congrats on bringing {person} on as {role}"
        elif role:
            score = 60
            text = f"Saw the new {role} hire"
        else:
            return None
        
        return {
            'text': text,
            'score': score,
            'tier': self._classify_tier(score),
            'source': 'leadership',
            'signals_used': ['leadership_change']
        }
    
    def try_content_marketing_hook(self, lead: Dict, apollo: Dict, web: Dict) -> Optional[Dict]:
        """Generate hook from content/thought leadership."""
        content = web.get('content_signals', {})
        
        popular_post = content.get('popular_blog_post')
        topic = content.get('topic')
        
        if not popular_post:
            return None
        
        score = 50
        text = f"Read your recent piece on {topic if topic else 'the blog'}"
        
        return {
            'text': text,
            'score': score,
            'tier': self._classify_tier(score),
            'source': 'content',
            'signals_used': ['content_marketing']
        }
    
    def try_customer_win_hook(self, lead: Dict, apollo: Dict, web: Dict) -> Optional[Dict]:
        """Generate hook from customer wins/logos."""
        customers = web.get('customer_wins', [])
        
        if not customers:
            return None
        
        win = customers[0]
        customer_name = win.get('customer_name')
        
        if not customer_name:
            return None
        
        score = 65
        text = f"Saw the {customer_name} customer win"
        
        customer_industry = win.get('industry')
        if customer_industry:
            text += f" — breaking into {customer_industry} is a strong signal"
            score += 10
        
        return {
            'text': text,
            'score': score,
            'tier': self._classify_tier(score),
            'source': 'customer_win',
            'signals_used': ['customer_announcement']
        }
    
    def try_event_participation_hook(self, lead: Dict, apollo: Dict, web: Dict) -> Optional[Dict]:
        """Generate hook from conference/event participation."""
        events = web.get('event_participation', [])
        
        if not events:
            return None
        
        event = events[0]
        event_name = event.get('event_name')
        role = event.get('participation_role')
        
        if not event_name:
            return None
        
        score = 55
        if role and role.lower() in ['speaker', 'keynote', 'panelist']:
            text = f"Caught your {role} slot at {event_name}"
            score += 15
        else:
            text = f"Saw you're at {event_name}"
        
        return {
            'text': text,
            'score': score,
            'tier': self._classify_tier(score),
            'source': 'events',
            'signals_used': ['event_participation']
        }
    
    def try_office_expansion_hook(self, lead: Dict, apollo: Dict, web: Dict) -> Optional[Dict]:
        """Generate hook from office openings."""
        location_data = apollo.get('firmographic_context', {})
        new_office = web.get('new_office_opening', {})
        
        if not new_office:
            return None
        
        location = new_office.get('location')
        size = new_office.get('size')
        
        if not location:
            return None
        
        score = 60
        text = f"Noticed the new {location} office"
        
        if size:
            text += f" ({size} space)"
            score += 10
        
        text += " — expansion usually means ramping sales"
        
        return {
            'text': text,
            'score': score,
            'tier': self._classify_tier(score),
            'source': 'office_expansion',
            'signals_used': ['office_opening']
        }
    
    def try_award_recognition_hook(self, lead: Dict, apollo: Dict, web: Dict) -> Optional[Dict]:
        """Generate hook from awards or recognition."""
        awards = web.get('awards', [])
        
        if not awards:
            return None
        
        award = awards[0]
        award_name = award.get('name')
        
        if not award_name:
            return None
        
        score = 65
        text = f"Congrats on the {award_name} recognition"
        
        return {
            'text': text,
            'score': score,
            'tier': self._classify_tier(score),
            'source': 'awards',
            'signals_used': ['award_recognition']
        }
    
    def try_product_pivot_hook(self, lead: Dict, apollo: Dict, web: Dict) -> Optional[Dict]:
        """Generate hook from product pivots or repositioning."""
        pivot_data = web.get('repositioning', {})
        
        old_positioning = pivot_data.get('old')
        new_positioning = pivot_data.get('new')
        
        if not (old_positioning and new_positioning):
            return None
        
        score = 70
        text = f"Following your shift from {old_positioning} to {new_positioning}"
        
        return {
            'text': text,
            'score': score,
            'tier': self._classify_tier(score),
            'source': 'pivot',
            'signals_used': ['product_repositioning']
        }
    
    # ========== HELPER METHODS ==========
    
    def _classify_tier(self, score: int) -> str:
        """Classify hook quality into tiers."""
        if score >= 80:
            return 'platinum'
        elif score >= 60:
            return 'gold'
        elif score >= 40:
            return 'silver'
        else:
            return 'bronze'
    
    def _is_sales_marketing_tool(self, tool: str) -> bool:
        """Check if tool is sales/marketing related."""
        sales_tools = [
            'salesforce', 'hubspot', 'outreach', 'salesloft', 'apollo',
            'zoominfo', 'lusha', 'clearbit', 'gong', 'chorus',
            'linkedin', 'mailchimp', 'marketo', 'pardot'
        ]
        return any(st in tool.lower() for st in sales_tools)


# Usage example
if __name__ == "__main__":
    generator = HookGenerator()
    
    # Example lead data
    lead = {
        'company_name': 'TechCorp',
        'first_name': 'Sarah'
    }
    
    apollo_insights = {
        'funding_insights': {
            'stage': 'Series A',
            'formatted_amount': '$5M',
            'recency': 'fresh',
            'growth_phase': 'scaling'
        },
        'growth_signals': {
            'employee_count': 35,
            'growth_stage': 'early_growth'
        }
    }
    
    web_insights = {
        'recent_events': [
            {
                'type': 'product_launch',
                'product_name': 'AI Analytics Platform',
                'feature': 'real-time insights'
            }
        ]
    }
    
    hook_result = generator.generate_hook(lead, apollo_insights, web_insights)
    
    if hook_result:
        print(f"Hook: {hook_result['text']}")
        print(f"Score: {hook_result['score']}/100")
        print(f"Tier: {hook_result['tier']}")
        print(f"Source: {hook_result['source']}")
    else:
        print("No quality hook could be generated - skip this lead")


def prioritize_hooks(hooks: list) -> list:
    # Event-driven first: launch/hiring/changelog/funding, then infra mentions
    def score(h):
        t = (h or '').lower()
        evt = any(k in t for k in ['launch','hiring','changelog','funding','press','announc'])
        infra = any(k in t for k in ['spf','font api','dns'])
        return (0 if evt else (2 if infra else 1), -len(t))
    return sorted(hooks or [], key=score)
