"""
Design Analyzer Agent
Analyzes website design, color palette, and UX issues
"""

import httpx
from bs4 import BeautifulSoup
import logging
from typing import Dict, Any, List
import re

logger = logging.getLogger(__name__)


class DesignAnalyzerAgent:
    def __init__(self, db_manager):
        self.db = db_manager
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

    async def analyze_website(self, lead_id: str, website_url: str):
        """
        Main design analysis workflow
        Analyzes colors, typography, layout, and identifies pain points
        """
        try:
            logger.info(f"Starting design analysis for lead {lead_id}")
            
            # Fetch website
            html_content, css_content = await self._fetch_website_assets(website_url)
            
            if not html_content:
                logger.error(f"Failed to fetch website: {website_url}")
                return
            
            soup = BeautifulSoup(html_content, 'lxml')
            
            # Perform analysis
            analysis = {
                "color_palette": self._extract_colors(html_content, css_content),
                "typography": self._analyze_typography(soup),
                "layout_issues": self._detect_layout_issues(soup),
                "mobile_responsive": self._check_mobile_responsive(html_content),
                "performance_score": await self._estimate_performance(website_url),
                "accessibility_score": self._check_accessibility(soup),
                "pain_points": self._identify_pain_points(soup, html_content),
                "recommendations": []
            }
            
            # Generate recommendations
            analysis["recommendations"] = self._generate_recommendations(analysis)
            
            # Save to database
            await self.db.save_design_analysis(lead_id, website_url, analysis)
            
            logger.info(f"Design analysis completed for lead {lead_id}")
            
        except Exception as e:
            logger.error(f"Error analyzing website for lead {lead_id}: {str(e)}")

    async def _fetch_website_assets(self, url: str):
        """Fetch HTML and CSS content"""
        try:
            async with httpx.AsyncClient(timeout=30.0, headers=self.headers) as client:
                response = await client.get(url)
                response.raise_for_status()
                html = response.text
                
                # Try to fetch main CSS file
                soup = BeautifulSoup(html, 'lxml')
                css_links = soup.find_all('link', rel='stylesheet')
                css_content = ""
                
                if css_links:
                    try:
                        css_url = css_links[0].get('href')
                        if css_url and not css_url.startswith('http'):
                            from urllib.parse import urljoin
                            css_url = urljoin(url, css_url)
                        
                        if css_url:
                            css_response = await client.get(css_url)
                            css_content = css_response.text
                    except:
                        pass
                
                return html, css_content
                
        except Exception as e:
            logger.error(f"Error fetching assets from {url}: {str(e)}")
            return "", ""

    def _extract_colors(self, html: str, css: str) -> Dict[str, List[str]]:
        """Extract color palette from HTML and CSS"""
        colors = {
            "hex_colors": [],
            "rgb_colors": [],
            "primary_colors": []
        }
        
        combined_content = html + css
        
        # Extract hex colors
        hex_pattern = r'#([A-Fa-f0-9]{6}|[A-Fa-f0-9]{3})\b'
        hex_colors = re.findall(hex_pattern, combined_content)
        colors["hex_colors"] = list(set(['#' + c for c in hex_colors]))[:10]
        
        # Extract RGB colors
        rgb_pattern = r'rgba?\(\s*\d+\s*,\s*\d+\s*,\s*\d+\s*(?:,\s*[\d.]+\s*)?\)'
        rgb_colors = re.findall(rgb_pattern, combined_content)
        colors["rgb_colors"] = list(set(rgb_colors))[:10]
        
        # Identify most common colors as primary
        if colors["hex_colors"]:
            colors["primary_colors"] = colors["hex_colors"][:3]
        
        return colors

    def _analyze_typography(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Analyze typography usage"""
        typography = {
            "font_families": [],
            "heading_structure": {},
            "text_issues": []
        }
        
        # Extract font families from inline styles
        elements_with_style = soup.find_all(style=True)
        for elem in elements_with_style:
            style = elem.get('style', '')
            if 'font-family' in style:
                match = re.search(r'font-family:\s*([^;]+)', style)
                if match:
                    typography["font_families"].append(match.group(1).strip())
        
        typography["font_families"] = list(set(typography["font_families"]))[:5]
        
        # Analyze heading structure
        for i in range(1, 7):
            headings = soup.find_all(f'h{i}')
            if headings:
                typography["heading_structure"][f"h{i}"] = len(headings)
        
        # Check for common issues
        if not soup.find('h1'):
            typography["text_issues"].append("Missing H1 heading")
        
        if len(soup.find_all('h1')) > 1:
            typography["text_issues"].append("Multiple H1 headings found")
        
        return typography

    def _detect_layout_issues(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Detect common layout issues"""
        issues = {
            "missing_alt_tags": 0,
            "broken_images": 0,
            "layout_problems": []
        }
        
        # Check for images without alt tags
        images = soup.find_all('img')
        for img in images:
            if not img.get('alt'):
                issues["missing_alt_tags"] += 1
        
        # Check for common layout problems
        if not soup.find('nav'):
            issues["layout_problems"].append("No navigation element found")
        
        if not soup.find('footer'):
            issues["layout_problems"].append("No footer element found")
        
        # Check for empty divs
        empty_divs = len([div for div in soup.find_all('div') if not div.get_text(strip=True)])
        if empty_divs > 10:
            issues["layout_problems"].append(f"Too many empty divs ({empty_divs})")
        
        return issues

    def _check_mobile_responsive(self, html: str) -> bool:
        """Check if website appears to be mobile responsive"""
        responsive_indicators = [
            'viewport',
            'media query',
            'responsive',
            '@media',
            'mobile-friendly'
        ]
        
        html_lower = html.lower()
        return any(indicator in html_lower for indicator in responsive_indicators)

    async def _estimate_performance(self, url: str) -> int:
        """Estimate performance score (simplified)"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                import time
                start = time.time()
                response = await client.get(url)
                load_time = time.time() - start
                
                # Simple scoring based on load time
                if load_time < 1.0:
                    return 90
                elif load_time < 2.0:
                    return 75
                elif load_time < 3.0:
                    return 60
                else:
                    return 40
        except:
            return 50

    def _check_accessibility(self, soup: BeautifulSoup) -> int:
        """Check basic accessibility score"""
        score = 100
        
        # Check for alt tags
        images = soup.find_all('img')
        if images:
            images_without_alt = sum(1 for img in images if not img.get('alt'))
            score -= (images_without_alt / len(images)) * 30
        
        # Check for semantic HTML
        if not soup.find('main'):
            score -= 10
        if not soup.find('nav'):
            score -= 10
        
        # Check for ARIA labels
        aria_elements = soup.find_all(attrs={'aria-label': True})
        if len(aria_elements) < 3:
            score -= 10
        
        return int(max(score, 0))

    def _identify_pain_points(self, soup: BeautifulSoup, html: str) -> List[str]:
        """Identify website pain points for sales pitch"""
        pain_points = []
        
        # Design issues
        if not self._check_mobile_responsive(html):
            pain_points.append("Website may not be mobile-responsive")
        
        # Missing elements
        if not soup.find('h1'):
            pain_points.append("Missing primary heading (H1)")
        
        # Image optimization
        images = soup.find_all('img')
        images_without_alt = sum(1 for img in images if not img.get('alt'))
        if images_without_alt > 3:
            pain_points.append(f"{images_without_alt} images missing alt text (SEO issue)")
        
        # Call to action
        buttons = soup.find_all('button')
        cta_links = soup.find_all('a', class_=re.compile(r'(cta|call-to-action|button)', re.I))
        if len(buttons) + len(cta_links) < 2:
            pain_points.append("Limited call-to-action buttons")
        
        # Social proof
        testimonial_keywords = ['testimonial', 'review', 'customer', 'client']
        text = soup.get_text().lower()
        if not any(keyword in text for keyword in testimonial_keywords):
            pain_points.append("No visible social proof or testimonials")
        
        # Contact information
        if not soup.find('form') and 'contact' not in text:
            pain_points.append("No visible contact form")
        
        return pain_points

    def _generate_recommendations(self, analysis: Dict[str, Any]) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        # Performance recommendations
        if analysis["performance_score"] < 70:
            recommendations.append("Optimize page load speed for better user experience")
        
        # Accessibility recommendations
        if analysis["accessibility_score"] < 70:
            recommendations.append("Improve accessibility with ARIA labels and semantic HTML")
        
        # Mobile recommendations
        if not analysis["mobile_responsive"]:
            recommendations.append("Implement responsive design for mobile devices")
        
        # Layout recommendations
        if analysis["layout_issues"]["missing_alt_tags"] > 0:
            recommendations.append(f"Add alt text to {analysis['layout_issues']['missing_alt_tags']} images")
        
        # Typography recommendations
        if "Missing H1 heading" in analysis["typography"]["text_issues"]:
            recommendations.append("Add a clear H1 heading for SEO and accessibility")
        
        return recommendations
