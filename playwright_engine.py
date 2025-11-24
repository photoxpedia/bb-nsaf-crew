"""
Playwright Automation Engine for BB-NSAF-Crew
"""
import asyncio
import json
import re
from typing import Dict, Any, List, Optional, Tuple, Union
from pathlib import Path
from datetime import datetime
import base64
import uuid
from loguru import logger

from playwright.async_api import async_playwright, Page, Browser, BrowserContext, ElementHandle, Locator
from playwright.async_api import TimeoutError as PlaywrightTimeoutError

from config import Config
from brain_integration import CognitiveMemoryManager


class PlaywrightEngine:
    """Advanced Playwright automation engine with cognitive memory"""
    
    def __init__(self, config: Config, memory_manager: CognitiveMemoryManager):
        self.config = config
        self.memory = memory_manager
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
        
        # Element discovery strategies
        self.discovery_strategies = [
            self._find_by_text,
            self._find_by_aria_label,
            self._find_by_role,
            self._find_by_placeholder,
            self._find_by_test_id,
            self._find_by_css_selector,
            self._find_by_xpath
        ]
        
        # Action execution history
        self.action_history = []
        self.performance_metrics = {
            "total_actions": 0,
            "successful_actions": 0,
            "failed_actions": 0,
            "average_duration": 0.0,
            "element_discovery_success": 0,
            "element_discovery_attempts": 0
        }
    
    async def initialize(self) -> bool:
        """Initialize Playwright browser"""
        try:
            self.playwright = await async_playwright().start()
            
            browser_type = getattr(self.playwright, self.config.playwright.browser)
            self.browser = await browser_type.launch(
                headless=self.config.playwright.headless,
                slow_mo=self.config.playwright.slow_mo
            )
            
            self.context = await self.browser.new_context(
                viewport=self.config.playwright.viewport
            )
            
            # Set default timeout
            self.context.set_default_timeout(self.config.playwright.timeout)
            
            self.page = await self.context.new_page()
            
            # Store initialization in working memory
            await self.memory.store_working_context("browser_init", {
                "browser": self.config.playwright.browser,
                "viewport": self.config.playwright.viewport,
                "headless": self.config.playwright.headless
            })
            
            logger.info(f"Playwright initialized with {self.config.playwright.browser}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize Playwright: {e}")
            return False
    
    async def shutdown(self):
        """Shutdown Playwright browser"""
        try:
            if self.page:
                await self.page.close()
            if self.context:
                await self.context.close()
            if self.browser:
                await self.browser.close()
            if self.playwright:
                await self.playwright.stop()
                
            logger.info("Playwright shutdown completed")
            
        except Exception as e:
            logger.error(f"Error during Playwright shutdown: {e}")
    
    async def navigate_to_url(self, url: str, wait_for: str = "load") -> Dict[str, Any]:
        """Navigate to a URL with memory integration"""
        start_time = datetime.utcnow()
        navigation_result = {
            "action": "navigate",
            "url": url,
            "timestamp": start_time.isoformat(),
            "success": False,
            "duration": 0.0,
            "page_info": {},
            "error": None
        }
        
        try:
            # Check for similar past navigations
            similar_navigations = await self.memory.recall_similar_tasks(f"navigate to {url}")
            if similar_navigations:
                logger.info(f"Found {len(similar_navigations)} similar navigations in memory")
            
            # Perform navigation
            response = await self.page.goto(url, wait_until=wait_for)
            
            # Wait for page to stabilize
            await self.page.wait_for_load_state("networkidle", timeout=10000)
            
            # Gather page information
            page_info = await self._analyze_page()
            navigation_result["page_info"] = page_info
            navigation_result["success"] = True
            
            # Store navigation in episodic memory
            await self.memory.store_task_execution(
                f"Navigate to {url}",
                navigation_result
            )
            
            # Store page structure in semantic memory
            await self.memory.store_domain_knowledge(
                f"page_structure_{url}",
                page_info
            )
            
            logger.info(f"Successfully navigated to {url}")
            
        except Exception as e:
            navigation_result["error"] = str(e)
            logger.error(f"Navigation to {url} failed: {e}")
        
        finally:
            navigation_result["duration"] = (datetime.utcnow() - start_time).total_seconds()
            self.action_history.append(navigation_result)
            self._update_performance_metrics(navigation_result)
        
        return navigation_result
    
    async def find_element(self, 
                          selector: str, 
                          context: Optional[Dict[str, Any]] = None,
                          timeout: int = 10000) -> Tuple[Optional[Locator], Dict[str, Any]]:
        """Find element using multiple strategies with memory assistance"""
        context = context or {}
        find_result = {
            "action": "find_element",
            "selector": selector,
            "context": context,
            "timestamp": datetime.utcnow().isoformat(),
            "success": False,
            "strategy_used": None,
            "attempts": [],
            "element_info": {}
        }
        
        # Check procedural memory for successful element finding strategies
        relevant_skills = await self.memory.recall_relevant_skills(f"find element {selector}")
        
        # Try each discovery strategy
        element = None
        for strategy in self.discovery_strategies:
            attempt = {
                "strategy": strategy.__name__,
                "success": False,
                "error": None
            }
            
            try:
                self.performance_metrics["element_discovery_attempts"] += 1
                element = await strategy(selector, timeout)
                
                if element:
                    attempt["success"] = True
                    find_result["success"] = True
                    find_result["strategy_used"] = strategy.__name__
                    
                    # Get element information
                    element_info = await self._get_element_info(element)
                    find_result["element_info"] = element_info
                    
                    # Store successful strategy in procedural memory
                    await self.memory.store_skill_learning(
                        f"find_element_{strategy.__name__}",
                        {
                            "selector": selector,
                            "context": context,
                            "element_info": element_info
                        },
                        1.0  # High performance score for success
                    )
                    
                    self.performance_metrics["element_discovery_success"] += 1
                    break
                    
            except Exception as e:
                attempt["error"] = str(e)
            
            find_result["attempts"].append(attempt)
        
        if not element:
            # Store failure for learning
            await self.memory.store_skill_learning(
                f"find_element_failed",
                {
                    "selector": selector,
                    "context": context,
                    "attempts": find_result["attempts"]
                },
                0.0  # Low performance score for failure
            )
        
        return element, find_result
    
    async def click_element(self, 
                          selector: str, 
                          context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Click an element with cognitive assistance"""
        click_result = {
            "action": "click",
            "selector": selector,
            "context": context or {},
            "timestamp": datetime.utcnow().isoformat(),
            "success": False,
            "find_result": {},
            "click_info": {},
            "error": None
        }
        
        try:
            # Find the element
            element, find_result = await self.find_element(selector, context)
            click_result["find_result"] = find_result
            
            if element:
                # Get element state before click
                pre_click_info = await self._get_element_info(element)
                
                # Perform click with retry logic
                success = await self._robust_click(element)
                
                if success:
                    # Wait for potential page changes
                    await asyncio.sleep(0.5)
                    
                    # Get element state after click (if still exists)
                    post_click_info = {}
                    try:
                        if await element.is_visible():
                            post_click_info = await self._get_element_info(element)
                    except:
                        pass  # Element might have been removed or page changed
                    
                    click_result["success"] = True
                    click_result["click_info"] = {
                        "pre_click": pre_click_info,
                        "post_click": post_click_info
                    }
                    
                    # Store successful click pattern
                    await self.memory.store_skill_learning(
                        "click_element",
                        {
                            "selector": selector,
                            "element_info": pre_click_info,
                            "context": context
                        },
                        1.0
                    )
                    
                    logger.info(f"Successfully clicked element: {selector}")
                else:
                    click_result["error"] = "Click execution failed"
            else:
                click_result["error"] = "Element not found"
                
        except Exception as e:
            click_result["error"] = str(e)
            logger.error(f"Click action failed: {e}")
        
        finally:
            self.action_history.append(click_result)
            self._update_performance_metrics(click_result)
        
        return click_result
    
    async def extract_text(self, 
                         selector: str, 
                         context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Extract text from an element"""
        extract_result = {
            "action": "extract_text",
            "selector": selector,
            "context": context or {},
            "timestamp": datetime.utcnow().isoformat(),
            "success": False,
            "text": "",
            "find_result": {},
            "error": None
        }
        
        try:
            element, find_result = await self.find_element(selector, context)
            extract_result["find_result"] = find_result
            
            if element:
                text = await element.text_content()
                extract_result["text"] = text or ""
                extract_result["success"] = True
                
                # Store extraction pattern
                await self.memory.store_skill_learning(
                    "extract_text",
                    {
                        "selector": selector,
                        "text_length": len(extract_result["text"]),
                        "context": context
                    },
                    1.0 if text else 0.5
                )
                
                logger.info(f"Extracted text ({len(extract_result['text'])} chars): {selector}")
            else:
                extract_result["error"] = "Element not found"
                
        except Exception as e:
            extract_result["error"] = str(e)
            logger.error(f"Text extraction failed: {e}")
        
        finally:
            self.action_history.append(extract_result)
            self._update_performance_metrics(extract_result)
        
        return extract_result
    
    async def extract_all_links(self) -> Dict[str, Any]:
        """Extract all links from the current page"""
        extract_result = {
            "action": "extract_all_links",
            "timestamp": datetime.utcnow().isoformat(),
            "success": False,
            "links": [],
            "error": None
        }
        
        try:
            links = await self.page.query_selector_all("a[href]")
            
            for link in links:
                href = await link.get_attribute("href")
                text = await link.text_content()
                
                if href:
                    extract_result["links"].append({
                        "href": href,
                        "text": (text or "").strip(),
                        "absolute_url": await self.page.evaluate(
                            f"(href) => new URL(href, location.href).href", href
                        )
                    })
            
            extract_result["success"] = True
            
            # Store link extraction in semantic memory
            await self.memory.store_domain_knowledge(
                f"page_links_{await self.page.url}",
                {
                    "total_links": len(extract_result["links"]),
                    "links": extract_result["links"][:10],  # Store first 10 for efficiency
                    "url": await self.page.url
                }
            )
            
            logger.info(f"Extracted {len(extract_result['links'])} links")
            
        except Exception as e:
            extract_result["error"] = str(e)
            logger.error(f"Link extraction failed: {e}")
        
        finally:
            self.action_history.append(extract_result)
            self._update_performance_metrics(extract_result)
        
        return extract_result
    
    async def take_screenshot(self, name: Optional[str] = None) -> Dict[str, Any]:
        """Take a screenshot of the current page"""
        screenshot_result = {
            "action": "screenshot",
            "timestamp": datetime.utcnow().isoformat(),
            "success": False,
            "path": "",
            "base64": "",
            "error": None
        }
        
        try:
            if not name:
                name = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            
            screenshot_path = Path("./screenshots") / name
            screenshot_path.parent.mkdir(exist_ok=True)
            
            # Take screenshot
            screenshot_bytes = await self.page.screenshot(
                path=str(screenshot_path),
                full_page=True
            )
            
            screenshot_result["path"] = str(screenshot_path)
            screenshot_result["base64"] = base64.b64encode(screenshot_bytes).decode()
            screenshot_result["success"] = True
            
            # Store screenshot in multimodal memory
            await self.memory.brain.store_multimodal_memory(
                content=f"Screenshot of {await self.page.url}",
                data=screenshot_result["base64"],
                modality="image",
                memory_type="episodic",
                metadata={"url": await self.page.url, "path": screenshot_result["path"]}
            )
            
            logger.info(f"Screenshot saved: {screenshot_path}")
            
        except Exception as e:
            screenshot_result["error"] = str(e)
            logger.error(f"Screenshot failed: {e}")
        
        finally:
            self.action_history.append(screenshot_result)
        
        return screenshot_result
    
    # Element discovery strategies
    async def _find_by_text(self, selector: str, timeout: int) -> Optional[Locator]:
        """Find element by text content"""
        return self.page.get_by_text(selector, exact=False).first
    
    async def _find_by_aria_label(self, selector: str, timeout: int) -> Optional[Locator]:
        """Find element by aria-label"""
        return self.page.get_by_label(selector).first
    
    async def _find_by_role(self, selector: str, timeout: int) -> Optional[Locator]:
        """Find element by role"""
        # Parse role and name from selector
        parts = selector.split(":")
        if len(parts) == 2:
            role, name = parts
            return self.page.get_by_role(role.strip(), name=name.strip()).first
        return None
    
    async def _find_by_placeholder(self, selector: str, timeout: int) -> Optional[Locator]:
        """Find element by placeholder"""
        return self.page.get_by_placeholder(selector).first
    
    async def _find_by_test_id(self, selector: str, timeout: int) -> Optional[Locator]:
        """Find element by test id"""
        return self.page.get_by_test_id(selector).first
    
    async def _find_by_css_selector(self, selector: str, timeout: int) -> Optional[Locator]:
        """Find element by CSS selector"""
        return self.page.locator(selector).first
    
    async def _find_by_xpath(self, selector: str, timeout: int) -> Optional[Locator]:
        """Find element by XPath"""
        if selector.startswith("//") or selector.startswith("./"):
            return self.page.locator(f"xpath={selector}").first
        return None
    
    async def _robust_click(self, element: Locator, max_attempts: int = 3) -> bool:
        """Perform robust click with retries"""
        for attempt in range(max_attempts):
            try:
                # Wait for element to be actionable
                await element.wait_for(state="visible", timeout=5000)
                await element.scroll_into_view_if_needed()
                
                # Try different click strategies
                if attempt == 0:
                    await element.click()
                elif attempt == 1:
                    await element.click(force=True)
                else:
                    # Use JavaScript click as last resort
                    await element.evaluate("element => element.click()")
                
                return True
                
            except Exception as e:
                if attempt == max_attempts - 1:
                    logger.warning(f"Click attempt {attempt + 1} failed: {e}")
                await asyncio.sleep(0.5)
        
        return False
    
    async def _analyze_page(self) -> Dict[str, Any]:
        """Analyze current page structure"""
        try:
            page_info = {
                "url": self.page.url,
                "title": await self.page.title(),
                "viewport": self.page.viewport_size,
                "elements": {
                    "links": await self.page.locator("a").count(),
                    "buttons": await self.page.locator("button").count(),
                    "inputs": await self.page.locator("input").count(),
                    "forms": await self.page.locator("form").count(),
                    "images": await self.page.locator("img").count()
                },
                "accessibility": {
                    "landmarks": await self.page.locator("[role]").count(),
                    "headings": await self.page.locator("h1, h2, h3, h4, h5, h6").count(),
                    "aria_labels": await self.page.locator("[aria-label]").count()
                }
            }
            
            return page_info
            
        except Exception as e:
            logger.warning(f"Page analysis failed: {e}")
            return {"url": self.page.url, "error": str(e)}
    
    async def _get_element_info(self, element: Locator) -> Dict[str, Any]:
        """Get comprehensive element information"""
        try:
            element_info = {
                "tag": await element.evaluate("el => el.tagName.toLowerCase()"),
                "text": await element.text_content(),
                "visible": await element.is_visible(),
                "enabled": await element.is_enabled(),
                "attributes": {}
            }
            
            # Get common attributes
            common_attrs = ["id", "class", "name", "type", "href", "src", "alt", "title", "role"]
            for attr in common_attrs:
                value = await element.get_attribute(attr)
                if value:
                    element_info["attributes"][attr] = value
            
            return element_info
            
        except Exception as e:
            return {"error": str(e)}
    
    def _update_performance_metrics(self, action_result: Dict[str, Any]):
        """Update performance metrics"""
        self.performance_metrics["total_actions"] += 1
        
        if action_result.get("success"):
            self.performance_metrics["successful_actions"] += 1
        else:
            self.performance_metrics["failed_actions"] += 1
        
        duration = action_result.get("duration", 0)
        if duration > 0:
            # Update average duration
            total_duration = (self.performance_metrics["average_duration"] * 
                            (self.performance_metrics["total_actions"] - 1) + duration)
            self.performance_metrics["average_duration"] = total_duration / self.performance_metrics["total_actions"]
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get current performance statistics"""
        stats = self.performance_metrics.copy()
        
        if stats["total_actions"] > 0:
            stats["success_rate"] = stats["successful_actions"] / stats["total_actions"]
        else:
            stats["success_rate"] = 0.0
        
        if stats["element_discovery_attempts"] > 0:
            stats["element_discovery_rate"] = stats["element_discovery_success"] / stats["element_discovery_attempts"]
        else:
            stats["element_discovery_rate"] = 0.0
        
        return stats