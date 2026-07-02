import asyncio
import re
from typing import List
from playwright.async_api import async_playwright
from utils.logger import get_logger
from models.business import BusinessLead

logger = get_logger(__name__)

class BusinessSearcher:
    """Searches for businesses based on city and category using Google Maps via Playwright."""
    
    def __init__(self, headless: bool = True):
        self.headless = headless
        
    async def search(self, city: str, category: str, max_count: int) -> List[BusinessLead]:
        """
        Perform a search query on Google Maps and return a list of BusinessLead objects.
        """
        query = f"{category} in {city}"
        logger.info(f"Starting Google Maps search for: '{query}'")
        
        leads = []
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=self.headless)
            context = await browser.new_context(
                viewport={"width": 1280, "height": 800},
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
            page = await context.new_page()
            
            try:
                url = f"https://www.google.com/maps/search/{query.replace(' ', '+')}"
                logger.debug(f"Navigating to {url}")
                
                await page.goto(url, timeout=60000)
                
                # Wait for the feed to appear
                try:
                    await page.wait_for_selector('div[role="feed"]', timeout=15000)
                except Exception:
                    logger.warning("Feed not found, possibly no results or different UI.")
                    await browser.close()
                    return leads
                    
                feed_selector = 'div[role="feed"]'
                
                # Scroll to load requested count
                while len(leads) < max_count:
                    elements = await page.query_selector_all('div[role="feed"] > div > div > a')
                    
                    # Process current elements
                    for i in range(len(elements)):
                        if len(leads) >= max_count:
                            break
                            
                        # Re-query all elements to avoid stale element references after clicking
                        current_elements = await page.query_selector_all('div[role="feed"] > div > div > a')
                        if i >= len(current_elements):
                            break
                            
                        element = current_elements[i]
                        
                        href = await element.get_attribute("href")
                        if not href or "/maps/place/" not in href:
                            continue
                            
                        name = await element.get_attribute("aria-label")
                        if not name:
                            continue
                            
                        if any(l.name == name for l in leads):
                            continue
                            
                        logger.debug(f"Extracting details for: {name}")
                        
                        # Click to open details panel
                        try:
                            await element.scroll_into_view_if_needed(timeout=3000)
                            await element.click(timeout=3000, force=True)
                            # Wait for panel to load (name in h1)
                            await page.wait_for_selector('h1', timeout=5000)
                            await page.wait_for_timeout(1000) # extra wait for dynamic data to populate
                        except Exception as e:
                            logger.error(f"Failed to click/load details for {name}: {e}")
                            continue
                        
                        # Extract data from details panel
                        phone = ""
                        website = ""
                        address = ""
                        rating = None
                        reviews = None
                        
                        # Phone
                        try:
                            phone_el = await page.query_selector('button[data-tooltip="Copy phone number"]')
                            if phone_el:
                                phone_text = await phone_el.get_attribute("aria-label")
                                if phone_text:
                                    phone = phone_text.replace("Phone number: ", "").strip()
                        except Exception:
                            pass
                            
                        # Website
                        try:
                            website_el = await page.query_selector('a[data-tooltip="Open website"]')
                            if website_el:
                                website = await website_el.get_attribute("href")
                        except Exception:
                            pass
                            
                        # Address
                        try:
                            address_el = await page.query_selector('button[data-tooltip="Copy address"]')
                            if address_el:
                                addr_text = await address_el.get_attribute("aria-label")
                                if addr_text:
                                    address = addr_text.replace("Address: ", "").strip()
                        except Exception:
                            pass
                            
                        # Rating & Reviews
                        try:
                            rating_el = await page.query_selector('div.F7nice')
                            if rating_el:
                                r_text = await rating_el.inner_text()
                                # Usually looks like "4.3\n(1,234)" or "4.3 (123)"
                                match = re.search(r'([\d.]+)', r_text)
                                if match:
                                    rating = float(match.group(1))
                                
                                rev_match = re.search(r'\(([\d,]+)\)', r_text)
                                if rev_match:
                                    reviews = int(rev_match.group(1).replace(',', ''))
                        except Exception:
                            pass
                        
                        lead = BusinessLead(
                            name=name,
                            category=category,
                            city=city,
                            address=address,
                            phone_number=phone,
                            website=website or "",
                            ratings=rating,
                            reviews=reviews,
                            source="Google Maps"
                        )
                        leads.append(lead)
                        logger.info(f"Successfully added lead: {name}")
                    
                    if len(leads) >= max_count:
                        break
                        
                    # Scroll down to load more
                    logger.debug(f"Current leads: {len(leads)}. Scrolling for more...")
                    await page.evaluate(f'''
                        var feed = document.querySelector('{feed_selector}');
                        if (feed) {{
                            feed.scrollTo(0, feed.scrollHeight);
                        }}
                    ''')
                    
                    await page.wait_for_timeout(3000)
                    
                    # Check if reached the end
                    end_of_list = await page.query_selector('text="You\'ve reached the end of the list"')
                    if end_of_list:
                        logger.info("Reached the end of Google Maps results.")
                        break
                        
            except Exception as e:
                logger.error(f"Error during Google Maps search: {e}")
            finally:
                await browser.close()
                
        logger.info(f"Found {len(leads)} leads from Google Maps.")
        return leads
