"""Web scraping service using Playwright for headless browser automation."""

from playwright.async_api import async_playwright, Browser, Page
from typing import Optional, Dict, Any
import logging
import asyncio
from pathlib import Path
import base64

logger = logging.getLogger(__name__)


class WebScraper:
    """Service for scraping websites and capturing screenshots."""
    
    def __init__(
        self,
        headless: bool = True,
        timeout: int = 30000,
        viewport_width: int = 1920,
        viewport_height: int = 1080
    ):
        """
        Initialize web scraper.
        
        Args:
            headless: Run browser in headless mode
            timeout: Page load timeout in milliseconds
            viewport_width: Browser viewport width
            viewport_height: Browser viewport height
        """
        self.headless = headless
        self.timeout = timeout
        self.viewport = {"width": viewport_width, "height": viewport_height}
        self.browser: Optional[Browser] = None
        self.playwright = None
        
        logger.info("Web scraper initialized")
    
    async def start(self) -> None:
        """Start the browser."""
        try:
            self.playwright = await async_playwright().start()
            self.browser = await self.playwright.chromium.launch(headless=self.headless)
            logger.info("Browser started successfully")
        except Exception as e:
            error_msg = str(e)
            if "Executable doesn't exist" in error_msg or "browserType.launch" in error_msg:
                logger.error(
                    "Playwright browsers are not installed. "
                    "Run: python -m playwright install chromium"
                )
            else:
                logger.error(f"Error starting browser: {e}")
            raise
    
    async def stop(self) -> None:
        """Stop the browser."""
        if self.browser:
            await self.browser.close()
            self.browser = None
        if self.playwright:
            await self.playwright.stop()
            self.playwright = None
        logger.info("Browser stopped")
    
    async def capture_screenshot(
        self,
        url: str,
        output_path: Optional[str] = None,
        full_page: bool = True
    ) -> bytes:
        """
        Capture screenshot of a webpage.
        
        Args:
            url: URL to capture
            output_path: Optional path to save screenshot
            full_page: Capture full scrollable page
        
        Returns:
            Screenshot as bytes
        """
        if not self.browser:
            await self.start()
        
        page: Optional[Page] = None
        try:
            page = await self.browser.new_page(viewport=self.viewport)
            
            # Navigate to URL
            logger.info(f"Navigating to {url}")
            await page.goto(url, timeout=self.timeout, wait_until="networkidle")
            
            # Wait a bit for dynamic content
            await asyncio.sleep(2)
            
            # Capture screenshot
            screenshot_bytes = await page.screenshot(
                full_page=full_page,
                type="png"
            )
            
            # Save if path provided
            if output_path:
                Path(output_path).parent.mkdir(parents=True, exist_ok=True)
                with open(output_path, "wb") as f:
                    f.write(screenshot_bytes)
                logger.info(f"Screenshot saved to {output_path}")
            
            return screenshot_bytes
            
        except Exception as e:
            logger.error(f"Error capturing screenshot: {e}")
            raise
        finally:
            if page:
                await page.close()
    
    async def get_page_content(self, url: str) -> Dict[str, Any]:
        """
        Get page HTML content and metadata.
        
        Args:
            url: URL to scrape
        
        Returns:
            Dictionary with page content and metadata
        """
        if not self.browser:
            await self.start()
        
        page: Optional[Page] = None
        try:
            page = await self.browser.new_page(viewport=self.viewport)
            
            # Navigate to URL
            await page.goto(url, timeout=self.timeout, wait_until="networkidle")
            
            # Extract content
            title = await page.title()
            html = await page.content()
            url_final = page.url
            
            # Get visible text
            text_content = await page.evaluate("""
                () => document.body.innerText
            """)
            
            return {
                "title": title,
                "html": html,
                "text": text_content,
                "url": url_final,
                "success": True
            }
            
        except Exception as e:
            logger.error(f"Error getting page content: {e}")
            return {
                "title": "",
                "html": "",
                "text": "",
                "url": url,
                "success": False,
                "error": str(e)
            }
        finally:
            if page:
                await page.close()
    
    async def analyze_url(
        self,
        url: str,
        screenshot_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Analyze a URL by capturing screenshot and extracting content.
        
        Args:
            url: URL to analyze
            screenshot_path: Optional path to save screenshot
        
        Returns:
            Dictionary with screenshot and page data
        """
        try:
            # Capture screenshot
            screenshot_bytes = await self.capture_screenshot(
                url,
                output_path=screenshot_path
            )
            
            # Get page content
            page_data = await self.get_page_content(url)
            
            return {
                "screenshot": screenshot_bytes,
                "screenshot_path": screenshot_path,
                "page_data": page_data,
                "success": True
            }
            
        except Exception as e:
            logger.error(f"Error analyzing URL: {e}")
            return {
                "screenshot": None,
                "screenshot_path": None,
                "page_data": {},
                "success": False,
                "error": str(e)
            }
    
    async def __aenter__(self):
        """Context manager entry."""
        await self.start()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        await self.stop()
