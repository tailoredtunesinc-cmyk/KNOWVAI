"""
Lead Enrichment Agent
Scrapes and analyzes lead data from websites
"""

import httpx
from bs4 import BeautifulSoup
import logging
from typing import Dict, Any
import validators

logger = logging.getLogger(__name__)


class LeadEnrichmentAgent:
    def __init__(self, db_manager):
        self.db = db_manager
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

    async def enrich_lead(self, lead_id: str, website_url: str):
        """
        Main enrichment workflow
        Scrapes website and extracts business intelligence
        """
        try:
            logger.info(f"Starting enrichment for lead {lead_id}")
            
            # Validate URL
            if not validators.url(website_url):
                logger.error(f"Invalid URL: {website_url}")
                return

            # Fetch website content
            content = await self._fetch_website(website_url)
            if not content:
                logger.error(f"Failed to fetch website: {website_url}")
                return

            # Extract data
            enrichment_data = await self._extract_data(content)
            
            # Calculate lead score
            lead_score = self._calculate_lead_score(enrichment_data)
            
            # Save to database
            await self.db.update_lead_score(lead_id, lead_score)
            await self.db.save_agent_context(
                lead_id,
                "enrichment",
                enrichment_data,
                priority=1
            )
            
            logger.info(f"Enrichment completed for lead {lead_id}, score: {lead_score}")
            
        except Exception as e:
            logger.error(f"Error enriching lead {lead_id}: {str(e)}")

    async def _fetch_website(self, url: str) -> str:
        """Fetch website HTML content"""
        try:
            async with httpx.AsyncClient(timeout=30.0, headers=self.headers) as client:
                response = await client.get(url)
                response.raise_for_status()
                return response.text
        except Exception as e:
            logger.error(f"Error fetching {url}: {str(e)}")
            return ""

    async def _extract_data(self, html_content: str) -> Dict[str, Any]:
        """Extract business intelligence from HTML"""
        soup = BeautifulSoup(html_content, 'lxml')
        
        # Extract meta information
        title = soup.find('title').text if soup.find('title') else ""
        description = ""
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc:
            description = meta_desc.get('content', '')
        
        # Extract contact information
        contact_info = self._extract_contact_info(soup)
        
        # Extract technology stack indicators
        tech_stack = self._detect_tech_stack(html_content, soup)
        
        # Extract business indicators
        business_signals = self._extract_business_signals(soup)
        
        return {
            "title": title,
            "description": description,
            "contact_info": contact_info,
            "tech_stack": tech_stack,
            "business_signals": business_signals,
            "has_ecommerce": self._detect_ecommerce(soup),
            "has_blog": self._detect_blog(soup),
            "social_presence": self._extract_social_links(soup)
        }

    def _extract_contact_info(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extract contact information"""
        contact = {}
        
        # Look for email patterns
        text = soup.get_text()
        import re
        emails = re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text)
        if emails:
            contact['emails'] = list(set(emails))[:3]  # First 3 unique emails
        
        # Look for phone patterns
        phones = re.findall(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', text)
        if phones:
            contact['phones'] = list(set(phones))[:2]
        
        return contact

    def _detect_tech_stack(self, html: str, soup: BeautifulSoup) -> list:
        """Detect technology stack from HTML"""
        tech_stack = []
        
        # Check for common frameworks and libraries
        if 'react' in html.lower() or soup.find('div', id='root'):
            tech_stack.append('React')
        if 'vue' in html.lower():
            tech_stack.append('Vue')
        if 'angular' in html.lower():
            tech_stack.append('Angular')
        if 'wordpress' in html.lower() or '/wp-content/' in html:
            tech_stack.append('WordPress')
        if 'shopify' in html.lower():
            tech_stack.append('Shopify')
        if 'wix' in html.lower():
            tech_stack.append('Wix')
        
        return tech_stack

    def _extract_business_signals(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract business growth signals"""
        signals = {
            "has_pricing_page": False,
            "has_contact_form": False,
            "has_testimonials": False,
            "has_case_studies": False
        }
        
        # Check for pricing indicators
        links = [a.get('href', '').lower() for a in soup.find_all('a')]
        text_content = soup.get_text().lower()
        
        if any('pricing' in link or 'price' in link for link in links):
            signals["has_pricing_page"] = True
        
        if soup.find('form') or 'contact' in text_content:
            signals["has_contact_form"] = True
        
        if 'testimonial' in text_content or 'review' in text_content:
            signals["has_testimonials"] = True
        
        if 'case study' in text_content or 'case-study' in text_content:
            signals["has_case_studies"] = True
        
        return signals

    def _detect_ecommerce(self, soup: BeautifulSoup) -> bool:
        """Detect if site has ecommerce"""
        ecommerce_indicators = ['add to cart', 'shopping cart', 'checkout', 'product']
        text = soup.get_text().lower()
        return any(indicator in text for indicator in ecommerce_indicators)

    def _detect_blog(self, soup: BeautifulSoup) -> bool:
        """Detect if site has a blog"""
        links = [a.get('href', '').lower() for a in soup.find_all('a')]
        return any('blog' in link or 'news' in link for link in links)

    def _extract_social_links(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extract social media links"""
        social = {}
        social_platforms = {
            'linkedin': 'linkedin.com',
            'twitter': 'twitter.com',
            'facebook': 'facebook.com',
            'instagram': 'instagram.com',
            'youtube': 'youtube.com'
        }
        
        links = soup.find_all('a', href=True)
        for link in links:
            href = link['href'].lower()
            for platform, domain in social_platforms.items():
                if domain in href:
                    social[platform] = link['href']
        
        return social

    def _calculate_lead_score(self, enrichment_data: Dict[str, Any]) -> int:
        """Calculate lead score based on enrichment data"""
        score = 50  # Base score
        
        # Tech stack bonus
        if enrichment_data.get('tech_stack'):
            score += len(enrichment_data['tech_stack']) * 5
        
        # Business signals
        signals = enrichment_data.get('business_signals', {})
        if signals.get('has_pricing_page'):
            score += 10
        if signals.get('has_contact_form'):
            score += 5
        if signals.get('has_testimonials'):
            score += 10
        
        # Ecommerce bonus
        if enrichment_data.get('has_ecommerce'):
            score += 15
        
        # Social presence
        if enrichment_data.get('social_presence'):
            score += len(enrichment_data['social_presence']) * 3
        
        return min(score, 100)  # Cap at 100
