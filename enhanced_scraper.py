"""
Enhanced Web Scraper using BeautifulSoup
Replaces basic WebBaseLoader with intelligent content extraction
"""

import asyncio
import re
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from urllib.parse import urljoin, urlparse
import aiohttp
from bs4 import BeautifulSoup, Comment


class EnhancedWebScraper:
    """
    Advanced web scraper that extracts structured insights from company websites.
    Uses BeautifulSoup for intelligent HTML parsing and content extraction.
    """
    
    def __init__(self, timeout: int = 10, max_retries: int = 2):
        self.timeout = timeout
        self.max_retries = max_retries
        self.user_agent = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    
    async def research_lead(self, lead: Dict) -> Dict:
        """
        Main research method that returns structured insights.

        Returns:
            {
                'raw_text': str,
                'recent_events': List[Dict],
                'hiring_signals': Dict,
                'partnerships': List[Dict],
                'content_signals': Dict,
                'expansion_signals': Dict,
                'research_confidence': int (0-100)
            }
        """
        print("lead",lead)

        # Try multiple possible column names for website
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

        if not company_website or company_website.lower() == 'nan':
            return self._empty_research_result()
        
        if not company_website.startswith(("http://", "https://")):
            company_website = "https://" + company_website
        
        print(f"[ENHANCED SCRAPER] Starting research on {company_website}")
        
        # Scrape multiple pages in parallel
        pages_to_scrape = self._get_priority_pages(company_website)
        print(pages_to_scrape,"pages_to_scrape")
        results = await self._scrape_multiple_pages(pages_to_scrape)
        print(results,"results")
        
        # Extract structured insights
        insights = self._extract_insights(results, company_website)
        
        confidence = self._calculate_confidence(insights)
        insights['research_confidence'] = confidence
        
        print(f"✅ Research complete: {confidence}% confidence")
        print(f"   Events found: {len(insights['recent_events'])}")
        print(f"   Hiring signals: {'Yes' if insights['hiring_signals']['open_roles_count'] > 0 else 'No'}")
        
        return insights
    
    def _get_priority_pages(self, base_url: str) -> List[Tuple[str, str]]:
        """
        Return prioritized list of pages to scrape.
        Returns list of (url, page_type) tuples.
        """
        base = base_url.rstrip('/')
        
        return [
            (f"{base}/", "homepage"),
            (f"{base}/about", "about"),
            (f"{base}/about-us", "about"),
            (f"{base}/news", "news"),
            (f"{base}/blog", "blog"),
            (f"{base}/press", "news"),
            (f"{base}/newsroom", "news"),
            (f"{base}/careers", "careers"),
            (f"{base}/jobs", "careers"),
            (f"{base}/team", "team"),
            (f"{base}/case-studies", "case_studies"),
            (f"{base}/customers", "customers"),
            (f"{base}/partners", "partners"),
        ]
    
    async def _scrape_multiple_pages(self, pages: List[Tuple[str, str]]) -> Dict[str, Dict]:
        """Scrape multiple pages concurrently."""
        
        tasks = []
        for url, page_type in pages[:6]:  # Limit to 6 concurrent requests
            tasks.append(self._scrape_page(url, page_type))
        
        results_list = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Convert to dict, filtering out errors
        results = {}
        for i, result in enumerate(results_list):
            if isinstance(result, dict) and result.get('success'):
                page_type = pages[i][1]
                if page_type not in results:  # Keep first successful result per type
                    results[page_type] = result
        
        return results
    
    async def _scrape_page(self, url: str, page_type: str) -> Dict:
        """Scrape a single page with retries."""
        
        for attempt in range(self.max_retries):
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.get(
                        url,
                        timeout=aiohttp.ClientTimeout(total=self.timeout),
                        headers={'User-Agent': self.user_agent},
                        allow_redirects=True
                    ) as response:
                        
                        if response.status == 200:
                            html = await response.text()
                            
                            soup = BeautifulSoup(html, 'html.parser')
                            
                            # Extract structured data
                            parsed_data = {
                                'success': True,
                                'url': url,
                                'page_type': page_type,
                                'title': self._extract_title(soup),
                                'meta_description': self._extract_meta_description(soup),
                                'headings': self._extract_headings(soup),
                                'paragraphs': self._extract_paragraphs(soup),
                                'links': self._extract_links(soup, url),
                                'structured_data': self._extract_structured_data(soup),
                                'dates': self._extract_dates(soup),
                            }
                            
                            print(f"✅ Scraped {page_type}: {url}")
                            return parsed_data
                        
                        elif response.status == 404:
                            print(f"⚠️ Page not found: {url}")
                            return {'success': False, 'error': '404'}
                
            except asyncio.TimeoutError:
                print(f"⚠️ Timeout on {url} (attempt {attempt + 1}/{self.max_retries})")
            except Exception as e:
                print(f"⚠️ Error scraping {url}: {str(e)[:100]}")
        
        return {'success': False, 'error': 'max_retries_exceeded'}
    
    # ========== HTML EXTRACTION METHODS ==========
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """Extract page title."""
        title_tag = soup.find('title')
        if title_tag:
            return title_tag.get_text().strip()
        return ""
    
    def _extract_meta_description(self, soup: BeautifulSoup) -> str:
        """Extract meta description."""
        meta = soup.find('meta', attrs={'name': 'description'})
        if meta and meta.get('content'):
            return meta.get('content').strip()
        return ""
    
    def _extract_headings(self, soup: BeautifulSoup) -> List[str]:
        """Extract all headings (h1-h3)."""
        headings = []
        for tag in soup.find_all(['h1', 'h2', 'h3']):
            text = tag.get_text().strip()
            if text and len(text) > 5:  # Skip very short headings
                headings.append(text)
        return headings[:20]  # Limit to 20 headings
    
    def _extract_paragraphs(self, soup: BeautifulSoup) -> List[str]:
        """Extract meaningful paragraphs."""
        paragraphs = []
        
        # Remove unwanted elements
        for element in soup(['script', 'style', 'nav', 'footer', 'header']):
            element.decompose()
        
        for p in soup.find_all('p'):
            text = p.get_text().strip()
            # Only include substantial paragraphs
            if text and len(text) > 50 and len(text.split()) > 8:
                paragraphs.append(text)
        
        return paragraphs[:30]  # Limit to 30 paragraphs
    
    def _extract_links(self, soup: BeautifulSoup, base_url: str) -> List[Dict]:
        """Extract and categorize links."""
        links = []
        
        for a in soup.find_all('a', href=True):
            href = a['href']
            text = a.get_text().strip()
            
            # Convert relative URLs to absolute
            absolute_url = urljoin(base_url, href)
            
            # Categorize link
            category = self._categorize_link(absolute_url, text)
            
            if category:  # Only include categorized links
                links.append({
                    'url': absolute_url,
                    'text': text,
                    'category': category
                })
        
        return links[:50]  # Limit to 50 links
    
    def _categorize_link(self, url: str, text: str) -> Optional[str]:
        """Categorize a link by type."""
        url_lower = url.lower()
        text_lower = text.lower()
        
        # Careers/hiring
        if any(word in url_lower or word in text_lower for word in ['career', 'job', 'hiring', 'join', 'opening']):
            return 'careers'
        
        # News/press
        if any(word in url_lower or word in text_lower for word in ['news', 'press', 'announcement', 'blog']):
            return 'news'
        
        # Case studies/customers
        if any(word in url_lower or word in text_lower for word in ['case-study', 'customer', 'success', 'testimonial']):
            return 'social_proof'
        
        # Products
        if any(word in url_lower or word in text_lower for word in ['product', 'feature', 'solution', 'platform']):
            return 'product'
        
        # Partnership
        if any(word in url_lower or word in text_lower for word in ['partner', 'integration', 'ecosystem']):
            return 'partnership'
        
        return None
    
    def _extract_structured_data(self, soup: BeautifulSoup) -> Dict:
        """Extract JSON-LD structured data."""
        structured = {}
        
        for script in soup.find_all('script', type='application/ld+json'):
            try:
                import json
                data = json.loads(script.string)
                
                # Extract useful fields
                if isinstance(data, dict):
                    if data.get('@type') == 'Organization':
                        structured['organization'] = {
                            'name': data.get('name'),
                            'description': data.get('description'),
                            'founded': data.get('foundingDate'),
                            'employees': data.get('numberOfEmployees')
                        }
                    elif data.get('@type') == 'Article':
                        structured['latest_article'] = {
                            'title': data.get('headline'),
                            'date': data.get('datePublished'),
                            'author': data.get('author', {}).get('name') if isinstance(data.get('author'), dict) else None
                        }
            except:
                pass
        
        return structured
    
    def _extract_dates(self, soup: BeautifulSoup) -> List[Dict]:
        """Extract dates from content with context."""
        dates_found = []
        
        # Look for time tags
        for time_tag in soup.find_all('time'):
            date_str = time_tag.get('datetime') or time_tag.get_text()
            context = time_tag.find_parent(['article', 'div', 'section'])
            
            if context:
                context_text = context.get_text()[:200].strip()
            else:
                context_text = time_tag.get_text().strip()
            
            dates_found.append({
                'date': date_str,
                'context': context_text
            })
        
        # Look for date patterns in text
        date_patterns = [
            r'(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}',
            r'\d{1,2}/\d{1,2}/\d{4}',
            r'\d{4}-\d{2}-\d{2}'
        ]
        
        for p in soup.find_all(['p', 'div', 'span'], limit=100):
            text = p.get_text()
            for pattern in date_patterns:
                matches = re.finditer(pattern, text)
                for match in matches:
                    dates_found.append({
                        'date': match.group(),
                        'context': text[:200].strip()
                    })
        
        return dates_found[:10]  # Limit to 10 dates
    
    # ========== INSIGHT EXTRACTION METHODS ==========
    
    def _extract_insights(self, results: Dict[str, Dict], base_url: str) -> Dict:
        """Extract structured insights from scraped pages."""
        
        insights = {
            'raw_text': '',
            'recent_events': [],
            'hiring_signals': {'open_roles_count': 0, 'recent_hires_count': 0, 'key_role': None},
            'partnerships': [],
            'content_signals': {},
            'expansion_signals': {},
            'customer_wins': [],
            'awards': [],
            'leadership_changes': []
        }
        
        # Combine all text
        all_text_parts = []
        for page_type, data in results.items():
            if data.get('meta_description'):
                all_text_parts.append(data['meta_description'])
            for heading in data.get('headings', []):
                all_text_parts.append(heading)
            for para in data.get('paragraphs', [])[:5]:  # First 5 paragraphs per page
                all_text_parts.append(para)
        
        insights['raw_text'] = ' '.join(all_text_parts)[:5000]
        
        # Extract recent events from news/blog pages
        if 'news' in results or 'blog' in results:
            news_data = results.get('news') or results.get('blog')
            insights['recent_events'] = self._extract_events(news_data)
        
        # Extract hiring signals from careers page
        if 'careers' in results:
            insights['hiring_signals'] = self._extract_hiring_signals(results['careers'])
        
        # Extract partnerships
        if 'partners' in results:
            insights['partnerships'] = self._extract_partnerships(results['partners'])
        
        # Extract customer wins
        if 'customers' in results or 'case_studies' in results:
            customer_data = results.get('customers') or results.get('case_studies')
            insights['customer_wins'] = self._extract_customer_wins(customer_data)
        
        # Extract content signals from homepage
        if 'homepage' in results:
            insights['content_signals'] = self._extract_content_signals(results['homepage'])
        
        # Extract expansion signals from about/homepage
        about_data = results.get('about') or results.get('homepage')
        if about_data:
            insights['expansion_signals'] = self._extract_expansion_signals(about_data)
        
        return insights
    
    def _extract_events(self, news_data: Dict) -> List[Dict]:
        """Extract recent events from news/blog page."""
        events = []
        
        # Look for product launches
        for heading in news_data.get('headings', []):
            if any(word in heading.lower() for word in ['launch', 'release', 'announce', 'unveil', 'introduce']):
                events.append({
                    'type': 'product_launch',
                    'title': heading,
                    'product_name': self._extract_product_name(heading)
                })
        
        # Look for funding news
        for heading in news_data.get('headings', []):
            if any(word in heading.lower() for word in ['raise', 'funding', 'investment', 'series', 'million']):
                events.append({
                    'type': 'funding',
                    'title': heading,
                    'amount': self._extract_funding_amount(heading)
                })
        
        # Look for partnership announcements
        for heading in news_data.get('headings', []):
            if any(word in heading.lower() for word in ['partner', 'collaboration', 'integrate', 'alliance']):
                events.append({
                    'type': 'partnership',
                    'title': heading,
                    'partner_name': self._extract_partner_name(heading)
                })
        
        return events[:5]  # Top 5 events
    
    def _extract_hiring_signals(self, careers_data: Dict) -> Dict:
        """Extract hiring signals from careers page."""
        
        signals = {
            'open_roles_count': 0,
            'recent_hires_count': 0,
            'key_role': None
        }
        
        # Count job postings
        job_keywords = ['position', 'role', 'job', 'opening', 'hiring']
        job_count = 0
        
        for heading in careers_data.get('headings', []):
            if any(keyword in heading.lower() for keyword in job_keywords):
                job_count += 1
        
        # Also check links
        careers_links = [l for l in careers_data.get('links', []) if l['category'] == 'careers']
        job_count += len(careers_links)
        
        signals['open_roles_count'] = job_count
        
        # Look for key roles
        key_role_titles = ['vp', 'director', 'head of', 'chief', 'lead']
        for heading in careers_data.get('headings', []):
            if any(title in heading.lower() for title in key_role_titles):
                signals['key_role'] = heading
                break
        
        return signals
    
    def _extract_partnerships(self, partners_data: Dict) -> List[Dict]:
        """Extract partnership information."""
        partnerships = []
        
        for heading in partners_data.get('headings', []):
            # Look for company names (usually capitalized)
            words = heading.split()
            for word in words:
                if word[0].isupper() and len(word) > 3:
                    partnerships.append({
                        'partner_name': word,
                        'context': heading
                    })
        
        return partnerships[:5]
    
    def _extract_customer_wins(self, customer_data: Dict) -> List[Dict]:
        """Extract customer wins and logos."""
        wins = []
        
        # Look for company names in headings
        for heading in customer_data.get('headings', []):
            if any(word in heading.lower() for word in ['customer', 'client', 'success', 'case study']):
                wins.append({
                    'customer_name': heading,
                    'type': 'case_study'
                })
        
        return wins[:5]
    
    def _extract_content_signals(self, homepage_data: Dict) -> Dict:
        """Extract content marketing signals from homepage."""
        signals = {}
        
        # Look for popular content
        blog_links = [l for l in homepage_data.get('links', []) if l['category'] == 'news']
        if blog_links:
            signals['popular_blog_post'] = blog_links[0]['text']
            signals['topic'] = self._extract_topic(blog_links[0]['text'])
        
        return signals
    
    def _extract_expansion_signals(self, about_data: Dict) -> Dict:
        """Extract expansion signals."""
        signals = {}
        
        # Look for location mentions
        for para in about_data.get('paragraphs', []):
            if any(word in para.lower() for word in ['office', 'location', 'headquarters', 'expanding to']):
                # Extract location
                location_pattern = r'in ([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)'
                match = re.search(location_pattern, para)
                if match:
                    signals['new_office_location'] = match.group(1)
        
        return signals
    
    # ========== HELPER METHODS ==========
    
    def _extract_product_name(self, text: str) -> Optional[str]:
        """Extract product name from text."""
        # Look for capitalized words after launch/announce
        words = text.split()
        for i, word in enumerate(words):
            if word.lower() in ['launch', 'announce', 'unveil', 'introduce']:
                if i + 1 < len(words):
                    return words[i + 1]
        return None
    
    def _extract_funding_amount(self, text: str) -> Optional[str]:
        """Extract funding amount from text."""
        # Look for $X million/billion
        pattern = r'\$\d+(?:\.\d+)?\s*(?:million|billion|M|B)'
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group()
        return None
    
    def _extract_partner_name(self, text: str) -> Optional[str]:
        """Extract partner name from text."""
        # Look for "with [Company]"
        pattern = r'with\s+([A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)*)'
        match = re.search(pattern, text)
        if match:
            return match.group(1)
        return None
    
    def _extract_topic(self, text: str) -> Optional[str]:
        """Extract topic from text."""
        # Simple heuristic: return first few meaningful words
        words = text.split()[:5]
        return ' '.join(words) if words else None
    
    def _calculate_confidence(self, insights: Dict) -> int:
        """Calculate research confidence score (0-100)."""
        score = 0
        
        # Base score from raw text length
        if len(insights['raw_text']) > 3000:
            score += 30
        elif len(insights['raw_text']) > 1000:
            score += 20
        elif len(insights['raw_text']) > 500:
            score += 10
        
        # Events found
        score += min(len(insights['recent_events']) * 15, 30)
        
        # Hiring signals
        if insights['hiring_signals']['open_roles_count'] > 0:
            score += 15
        
        # Partnerships
        score += min(len(insights['partnerships']) * 5, 15)
        
        # Customer wins
        score += min(len(insights['customer_wins']) * 5, 10)
        
        return min(score, 100)
    
    def _empty_research_result(self) -> Dict:
        """Return empty research result structure."""
        return {
            'raw_text': 'No company website available.',
            'recent_events': [],
            'hiring_signals': {'open_roles_count': 0, 'recent_hires_count': 0, 'key_role': None},
            'partnerships': [],
            'content_signals': {},
            'expansion_signals': {},
            'customer_wins': [],
            'awards': [],
            'leadership_changes': [],
            'research_confidence': 0
        }


# Usage example
async def main():
    scraper = EnhancedWebScraper()
    
    lead = {
        'company_name': 'Anthropic',
        'company_website': 'https://www.anthropic.com'
    }
    
    results = await scraper.research_lead(lead)
    
    print("\n=== RESEARCH RESULTS ===")
    print(f"Confidence: {results['research_confidence']}%")
    print(f"\nRecent Events: {len(results['recent_events'])}")
    for event in results['recent_events']:
        print(f"  - {event['type']}: {event['title']}")
    
    print(f"\nHiring Signals:")
    print(f"  - Open roles: {results['hiring_signals']['open_roles_count']}")
    print(f"  - Key role: {results['hiring_signals']['key_role']}")
    
    print(f"\nPartnerships: {len(results['partnerships'])}")
    for partner in results['partnerships']:
        print(f"  - {partner['partner_name']}")
    
    print(f"\nRaw text length: {len(results['raw_text'])} chars")


if __name__ == "__main__":
    asyncio.run(main())
