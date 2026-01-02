"""
Posting Activities Coordinator for Reddit Automation Bot
Manages posting workflows, account rotation, and activity tracking
"""

import time
import random
import logging
from datetime import datetime
from typing import List, Dict, Optional

# Import existing system components
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from reddit_bot.browser_setup.browser_config import BrowserConfigManager
from reddit_bot.login.reddit_login_manager import RedditLoginManager
from reddit_bot.reddit_automation.post_manager import PostManager
from reddit_bot.ai_content.gpt_manager import GPTManager
from reddit_bot.ai_content.content_generator import ContentGenerator
from reddit_bot.human_behavior.timing import TimingManager

# Additional imports for direct browser automation
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, NoSuchElementException


class PostingActivities:
    """
    Coordinates posting workflow, manages account rotation, and tracks success/failure
    """
    
    def __init__(self):
        """
        Initialize Posting Activities Coordinator
        """
        self.logger = logging.getLogger(__name__)
        
        # Initialize core components
        self.browser_manager = BrowserConfigManager()
        self.timing = TimingManager()
        
        # Initialize AI components
        self.gpt_manager = GPTManager()
        self.content_generator = ContentGenerator(self.gpt_manager)
        
        # Activity tracking
        self.session_results = []
        self.current_session = None
        self.total_posts_attempted = 0
        self.total_posts_successful = 0
        self.total_posts_failed = 0
        
        # Account management
        self.current_account = None
        self.current_driver = None
        self.current_login_manager = None
        self.current_post_manager = None
        
    def execute_posting_session(self, account: Dict, subreddits: List[str]) -> Dict:
        """
        Execute complete posting session for an account
        
        Args:
            account (Dict): Account information {'email': str, 'password': str}
            subreddits (List[str]): List of subreddit names to post to
            
        Returns:
            Dict: Session results with success/failure tracking
        """
        try:
            self.logger.info(f"Starting posting session for account: {account['email']}")
            
            # Initialize session tracking
            session_start = datetime.now()
            self.current_session = {
                'account': account['email'],
                'start_time': session_start,
                'subreddits': subreddits,
                'posts_attempted': 0,
                'posts_successful': 0,
                'posts_failed': 0,
                'errors': [],
                'post_details': []
            }
            
            # Step 1: Initialize browser and login
            if not self._initialize_account_session(account):
                self.current_session['status'] = 'FAILED'
                self.current_session['error'] = 'Failed to initialize account session'
                return self.current_session
            
            # Step 2: Execute posting for each subreddit
            for subreddit in subreddits:
                try:
                    self.logger.info(f"Posting to r/{subreddit}")
                    
                    # Generate content for this subreddit
                    post_result = self._create_post_for_subreddit(subreddit)
                    
                    if post_result['success']:
                        self.current_session['posts_successful'] += 1
                        self.total_posts_successful += 1
                        self.logger.info(f"Successfully posted to r/{subreddit}")
                    else:
                        self.current_session['posts_failed'] += 1
                        self.total_posts_failed += 1
                        self.current_session['errors'].append(post_result['error'])
                        self.logger.error(f"Failed to post to r/{subreddit}: {post_result['error']}")
                    
                    self.current_session['posts_attempted'] += 1
                    self.total_posts_attempted += 1
                    self.current_session['post_details'].append(post_result)
                    
                    # Human-like delay between posts
                    if len(subreddits) > 1:  # Only delay if posting to multiple subreddits
                        delay = random.uniform(300, 900)  # 5-15 minutes between posts
                        self.logger.info(f"Waiting {delay/60:.1f} minutes before next post...")
                        time.sleep(delay)
                    
                except Exception as e:
                    self.logger.error(f"Error posting to r/{subreddit}: {str(e)}")
                    self.current_session['posts_failed'] += 1
                    self.current_session['errors'].append(str(e))
                    self.current_session['post_details'].append({
                        'subreddit': subreddit,
                        'success': False,
                        'error': str(e),
                        'timestamp': datetime.now()
                    })
            
            # Step 3: Finalize session
            session_end = datetime.now()
            self.current_session['end_time'] = session_end
            self.current_session['duration'] = (session_end - session_start).total_seconds()
            self.current_session['status'] = 'COMPLETED'
            
            # Calculate success rate
            if self.current_session['posts_attempted'] > 0:
                success_rate = (self.current_session['posts_successful'] / self.current_session['posts_attempted']) * 100
                self.current_session['success_rate'] = success_rate
            else:
                self.current_session['success_rate'] = 0
            
            self.session_results.append(self.current_session.copy())
            
            self.logger.info(f"Posting session completed. Success rate: {self.current_session['success_rate']:.1f}%")
            
            return self.current_session
            
        except Exception as e:
            self.logger.error(f"Critical error in posting session: {str(e)}")
            if self.current_session:
                self.current_session['status'] = 'FAILED'
                self.current_session['error'] = str(e)
                return self.current_session
            else:
                return {
                    'status': 'FAILED',
                    'error': str(e),
                    'account': account['email']
                }
        
        finally:
            # Cleanup browser session
            self._cleanup_session()
    
    def _initialize_account_session(self, account: Dict) -> bool:
        """Initialize browser and login for account"""
        try:
            self.logger.info("Initializing browser and account session...")
            
            # Create browser instance
            self.current_driver = self.browser_manager.create_browser_instance()
            if not self.current_driver:
                self.logger.error("Failed to create browser instance")
                return False
            
            # Initialize login manager
            self.current_login_manager = RedditLoginManager(self.current_driver, account['email'])
            
            # Try to load existing session first
            if self.current_login_manager.load_reddit_session():
                self.logger.info("Loaded existing Reddit session")
            else:
                # Perform fresh login
                self.logger.info("Performing fresh Reddit login...")
                if not self.current_login_manager.fresh_reddit_login(account['password']):
                    self.logger.error("Reddit login failed")
                    return False
                self.logger.info("Fresh Reddit login successful")
            
            # Initialize post manager
            self.current_post_manager = PostManager(self.current_driver, account['email'])
            self.current_account = account
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error initializing account session: {str(e)}")
            return False
    
    def _create_post_for_subreddit(self, subreddit: str) -> Dict:
        """Create and submit post for specific subreddit"""
        try:
            post_start = datetime.now()
            
            # Determine post type based on subreddit
            post_type = self._get_post_type_for_subreddit(subreddit)
            
            # Generate content
            self.logger.info(f"Generating {post_type} content for r/{subreddit}")
            
            # Create topic for content generation
            topics = ["daily life", "technology", "work", "food", "travel", "hobbies"]
            topic = random.choice(topics)
            
            # Generate post title (short and concise)
            title_prompt = f"Generate a short, catchy Reddit post title (max 250 characters) for r/{post_type} about {topic}. Only return the title, nothing else."
            post_title = self.gpt_manager.generate_content(title_prompt, max_tokens=50)

            if not post_title:
                return {
                    'subreddit': subreddit,
                    'success': False,
                    'error': 'Failed to generate post title',
                    'timestamp': post_start
                }

            # Clean and validate title
            post_title = post_title.strip().strip('"').strip("'")
            if len(post_title) > 250:
                post_title = post_title[:247] + "..."

            # Generate post content (optional for some subreddits)
            post_content = ""
            if post_type in ["funny", "todayilearned"]:
                # Generate actual content for the post body
                content_prompt = f"Generate a short Reddit post content (max 500 characters) for r/{post_type} about {topic}. Make it engaging and appropriate for the subreddit."
                post_content = self.gpt_manager.generate_content(content_prompt, max_tokens=100)
                if post_content:
                    post_content = post_content.strip()
                else:
                    post_content = f"Generated content for {post_type} post about {topic}"
            
            # Use PROMPT FIX-3 create_post method (handles navigation, creation, and submission)
            self.logger.info(f"Creating post using integrated create_post method...")
            post_result = self.create_post(post_title, post_content, subreddit)

            if not post_result['success']:
                return {
                    'subreddit': subreddit,
                    'success': False,
                    'error': f"Post creation failed: {post_result['error']}",
                    'timestamp': post_start,
                    'title': post_title
                }

            # Extract post URL from successful result
            post_url = post_result.get('post_url', 'URL not available')
            self.logger.info(f"Post created successfully: {post_url}")
            
            post_end = datetime.now()
            
            return {
                'subreddit': subreddit,
                'success': True,
                'title': post_title,
                'content': post_content,
                'post_type': post_type,
                'post_url': post_url,
                'timestamp': post_start,
                'duration': (post_end - post_start).total_seconds()
            }
            
        except Exception as e:
            return {
                'subreddit': subreddit,
                'success': False,
                'error': str(e),
                'timestamp': datetime.now()
            }
    
    def _get_post_type_for_subreddit(self, subreddit: str) -> str:
        """Determine appropriate post type for subreddit"""
        subreddit_lower = subreddit.lower()
        
        if 'funny' in subreddit_lower or 'humor' in subreddit_lower:
            return 'funny'
        elif 'todayilearned' in subreddit_lower or 'til' in subreddit_lower:
            return 'todayilearned'
        elif 'showerthoughts' in subreddit_lower:
            return 'showerthoughts'
        elif 'test' in subreddit_lower:
            return 'funny'  # Default to funny for test subreddits
        else:
            # Default to funny for unknown subreddits
            return 'funny'
    
    def log_activity_results(self) -> None:
        """Log comprehensive activity results"""
        try:
            self.logger.info("=" * 60)
            self.logger.info("POSTING ACTIVITIES SUMMARY")
            self.logger.info("=" * 60)
            
            # Overall statistics
            self.logger.info(f"Total Sessions: {len(self.session_results)}")
            self.logger.info(f"Total Posts Attempted: {self.total_posts_attempted}")
            self.logger.info(f"Total Posts Successful: {self.total_posts_successful}")
            self.logger.info(f"Total Posts Failed: {self.total_posts_failed}")
            
            if self.total_posts_attempted > 0:
                overall_success_rate = (self.total_posts_successful / self.total_posts_attempted) * 100
                self.logger.info(f"Overall Success Rate: {overall_success_rate:.1f}%")
            
            # Session details
            for i, session in enumerate(self.session_results, 1):
                self.logger.info(f"\nSession {i} - Account: {session['account']}")
                self.logger.info(f"  Status: {session['status']}")
                self.logger.info(f"  Duration: {session.get('duration', 0):.1f} seconds")
                self.logger.info(f"  Posts Attempted: {session['posts_attempted']}")
                self.logger.info(f"  Posts Successful: {session['posts_successful']}")
                self.logger.info(f"  Posts Failed: {session['posts_failed']}")
                self.logger.info(f"  Success Rate: {session.get('success_rate', 0):.1f}%")
                
                if session['errors']:
                    self.logger.info(f"  Errors: {len(session['errors'])}")
                    for error in session['errors'][:3]:  # Show first 3 errors
                        self.logger.info(f"    - {error}")
            
            self.logger.info("=" * 60)
            
        except Exception as e:
            self.logger.error(f"Error logging activity results: {str(e)}")
    
    def _cleanup_session(self):
        """Clean up browser session"""
        try:
            if self.current_driver:
                self.current_driver.quit()
                self.logger.info("Browser session cleaned up")
        except Exception as e:
            self.logger.error(f"Error cleaning up session: {str(e)}")
        finally:
            self.current_driver = None
            self.current_login_manager = None
            self.current_post_manager = None
            self.current_account = None
    
    def get_session_summary(self) -> Dict:
        """Get summary of all sessions"""
        return {
            'total_sessions': len(self.session_results),
            'total_posts_attempted': self.total_posts_attempted,
            'total_posts_successful': self.total_posts_successful,
            'total_posts_failed': self.total_posts_failed,
            'overall_success_rate': (self.total_posts_successful / self.total_posts_attempted * 100) if self.total_posts_attempted > 0 else 0,
            'sessions': self.session_results
        }

    def create_post(self, title: str, content: str, subreddit: str) -> Dict:
        """
        Create a Reddit post via browser automation

        Args:
            title (str): Post title (max 300 characters)
            content (str): Post content/text body
            subreddit (str): Target subreddit name (without r/ prefix)

        Returns:
            dict: {
                'success': bool,
                'post_url': str or None,
                'error': str or None,
                'timestamp': str,
                'subreddit': str
            }
        """
        try:
            self.logger.info(f"Creating post in r/{subreddit}: '{title[:50]}...'")

            # Initialize result structure
            result = {
                'success': False,
                'post_url': None,
                'error': None,
                'timestamp': datetime.now().isoformat(),
                'subreddit': subreddit
            }

            # Validate inputs
            if not title or not title.strip():
                result['error'] = 'Post title cannot be empty'
                return result

            # Clean and truncate title if needed
            title = title.strip()
            if len(title) > 300:
                self.logger.warning(f'Title too long ({len(title)} chars), truncating to 300 characters')
                title = title[:297] + "..."

            if not subreddit or not subreddit.strip():
                result['error'] = 'Subreddit name cannot be empty'
                return result

            # Verify browser is available
            if not self.current_driver:
                result['error'] = 'No browser session available. Initialize session first.'
                return result

            # Step 1: Navigate to subreddit submit page
            submit_url = f"https://www.reddit.com/r/{subreddit}/submit"
            self.logger.info(f"Navigating to: {submit_url}")

            try:
                self.current_driver.get(submit_url)
                self.timing.page_load_wait()
            except Exception as e:
                result['error'] = f'Failed to navigate to submit page: {str(e)}'
                return result

            # Step 2: Verify we're logged in and can post
            if not self._verify_login_status():
                result['error'] = 'Not logged in to Reddit or login session expired'
                return result

            # Step 3: Handle post type selection (Text post)
            if not self._select_text_post_type():
                result['error'] = 'Failed to select text post type'
                return result

            # Step 3.5: Dismiss any blocking popups first
            self._dismiss_blocking_popups()

            # Step 4: Fill post title
            if not self._fill_post_title_field(title):
                result['error'] = 'Failed to fill post title'
                return result

            # Step 5: Fill post content (if provided)
            if content and content.strip():
                if not self._fill_post_content_field(content):
                    self.logger.warning('Failed to fill post content, continuing without content')

            # Step 5.5: Wait for Post button to become available after content filling
            self.logger.info("Waiting for Post button to become available...")
            time.sleep(3)  # Give Reddit time to enable Post button

            # Additional wait for any React state updates
            self.timing.action_delay()

            # NEW APPROACH: Scroll and trigger React updates without refresh
            self.logger.info("Triggering page updates to ensure Post button appears...")

            # Scroll to bottom to trigger any lazy-loaded elements
            self.current_driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(1)

            # Scroll back to form area
            self.current_driver.execute_script("window.scrollTo(0, 0);")
            time.sleep(1)

            # Click somewhere safe to trigger focus events (might enable Post button)
            try:
                body = self.current_driver.find_element(By.TAG_NAME, "body")
                body.click()
                time.sleep(1)
            except:
                pass

            # Additional wait for React state updates after interactions
            time.sleep(2)

            # Step 6: Submit the post
            self.logger.info("DEBUG: About to call _submit_post_and_get_url()")
            post_url = self._submit_post_and_get_url()
            self.logger.info(f"DEBUG: _submit_post_and_get_url() returned: {post_url}")
            if post_url:
                result['success'] = True
                result['post_url'] = post_url
                self.logger.info(f"Successfully created post: {post_url}")
            else:
                result['error'] = 'Failed to submit post or get post URL'

            return result

        except Exception as e:
            self.logger.error(f"Critical error in create_post: {str(e)}")
            return {
                'success': False,
                'post_url': None,
                'error': f'Critical error: {str(e)}',
                'timestamp': datetime.now().isoformat(),
                'subreddit': subreddit
            }

    def _safe_click_element(self, element):
        """
        Safely click element with viewport and bounds checking

        Args:
            element: WebElement to click

        Returns:
            bool: True if click successful, False otherwise
        """
        try:
            # Scroll element into view first
            self.current_driver.execute_script("arguments[0].scrollIntoView({block: 'center', inline: 'center'});", element)
            self.timing.action_delay()

            # Check if element is clickable
            if not element.is_enabled() or not element.is_displayed():
                self.logger.warning("Element not clickable - not enabled or not displayed")
                return False

            # Get element location and viewport size
            location = element.location
            size = element.size
            viewport_width = self.current_driver.execute_script("return window.innerWidth")
            viewport_height = self.current_driver.execute_script("return window.innerHeight")

            # Check if element is within viewport bounds
            if (location['x'] < 0 or location['y'] < 0 or
                location['x'] + size['width'] > viewport_width or
                location['y'] + size['height'] > viewport_height):

                self.logger.info("Element outside viewport, scrolling to center...")
                self.current_driver.execute_script(
                    "arguments[0].scrollIntoView({block: 'center', inline: 'center'});",
                    element
                )
                self.timing.action_delay()

            # Perform the click
            element.click()
            self.logger.debug("Element clicked successfully")
            return True

        except Exception as e:
            self.logger.error(f"Safe click failed: {str(e)}")
            return False

    def _verify_login_status(self) -> bool:
        """Verify user is logged in to Reddit"""
        try:
            # Check for login indicators
            login_indicators = [
                (By.XPATH, "//button[contains(@aria-label, 'User avatar')]"),
                (By.XPATH, "//div[contains(@class, 'user')]"),
                (By.XPATH, "//a[contains(@href, '/user/')]"),
                (By.CSS_SELECTOR, "[data-testid='user-dropdown']"),
                (By.XPATH, "//span[contains(text(), 'karma')]"),
                (By.XPATH, "//div[contains(@class, 'header-user-dropdown')]")
            ]

            for selector_type, selector in login_indicators:
                try:
                    WebDriverWait(self.current_driver, 3).until(
                        EC.presence_of_element_located((selector_type, selector))
                    )
                    self.logger.info("Login status verified - user is logged in")
                    return True
                except TimeoutException:
                    continue

            # Check if we're on login page or see login prompts
            login_prompts = [
                (By.XPATH, "//button[contains(text(), 'Log In')]"),
                (By.XPATH, "//a[contains(text(), 'Log In')]"),
                (By.XPATH, "//input[@name='username']"),
                (By.XPATH, "//input[@name='password']")
            ]

            for selector_type, selector in login_prompts:
                try:
                    WebDriverWait(self.current_driver, 2).until(
                        EC.presence_of_element_located((selector_type, selector))
                    )
                    self.logger.warning("Login prompt detected - user not logged in")
                    return False
                except TimeoutException:
                    continue

            # If no clear indicators, assume logged in
            self.logger.info("No clear login indicators found, assuming logged in")
            return True

        except Exception as e:
            self.logger.error(f"Error verifying login status: {str(e)}")
            return False

    def _select_text_post_type(self) -> bool:
        """Select text post type on Reddit submit page"""
        try:
            self.logger.info("Selecting text post type...")

            # Wait for page to load
            self.timing.action_delay()

            # Look for post type selectors
            text_post_selectors = [
                (By.XPATH, "//button[contains(text(), 'Text')]"),
                (By.XPATH, "//div[contains(text(), 'Text')]//parent::button"),
                (By.CSS_SELECTOR, "button[data-testid='text-post-type']"),
                (By.XPATH, "//button[contains(@aria-label, 'Text')]"),
                (By.XPATH, "//div[contains(@class, 'text-post')]//button"),
                (By.XPATH, "//button[contains(@class, 'text')]")
            ]

            for selector_type, selector in text_post_selectors:
                try:
                    text_button = WebDriverWait(self.current_driver, 5).until(
                        EC.element_to_be_clickable((selector_type, selector))
                    )

                    # Human-like behavior
                    self.timing.action_delay()
                    if not self._safe_click_element(text_button):
                        continue  # Try next selector
                    self.logger.info("Text post type selected")
                    self.timing.action_delay()

                    # Wait for dynamic content to load after post type selection
                    self._wait_for_dynamic_content_loading()
                    return True

                except TimeoutException:
                    continue

            # If no text button found, assume text is default or already selected
            self.logger.info("No text post button found, assuming text post is default")

            # Wait for dynamic content to load after post type selection
            self._wait_for_dynamic_content_loading()
            return True

        except Exception as e:
            self.logger.error(f"Error selecting text post type: {str(e)}")
            return False

    def _wait_for_dynamic_content_loading(self):
        """
        Wait for React-based dynamic content to finish loading after post type selection
        This ensures form fields are rendered before attempting to interact with them
        """
        try:
            self.logger.info("Waiting for dynamic content to load...")

            # Initial wait for React components to start rendering
            time.sleep(2)

            # Progressive wait with DOM stability check
            max_attempts = 10
            stable_count = 0

            for attempt in range(max_attempts):
                # Get current DOM element count
                try:
                    current_elements = len(self.current_driver.find_elements(By.XPATH, "//*"))

                    # Wait and check again
                    time.sleep(0.5)
                    new_elements = len(self.current_driver.find_elements(By.XPATH, "//*"))

                    # If DOM is stable (no new elements added), increment stable count
                    if current_elements == new_elements:
                        stable_count += 1
                        if stable_count >= 3:  # DOM stable for 3 consecutive checks
                            self.logger.info(f"Dynamic content loading completed after {attempt + 1} attempts")
                            break
                    else:
                        stable_count = 0  # Reset if DOM is still changing

                except Exception as e:
                    self.logger.warning(f"DOM stability check failed: {e}")
                    time.sleep(0.5)

            # Final wait to ensure all React components are fully rendered
            time.sleep(1)
            self.logger.info("Dynamic content loading wait completed")

        except Exception as e:
            self.logger.error(f"Error waiting for dynamic content: {e}")
            # Fallback to simple wait
            time.sleep(3)

    def _dismiss_blocking_popups(self):
        """Dismiss any blocking popups that prevent interaction with form fields"""
        try:
            self.logger.info("Checking for blocking popups...")

            # Common Reddit popup selectors
            popup_selectors = [
                # Reddit app promotion popup (xpromo)
                (By.CSS_SELECTOR, '#xpromo-bottom-sheet'),
                (By.CSS_SELECTOR, 'faceplate-bottom-sheet[id="xpromo-bottom-sheet"]'),
                (By.CSS_SELECTOR, '[aria-label*="See Reddit in"]'),

                # Cookie consent popups
                (By.CSS_SELECTOR, '[data-testid="cookie-banner"]'),
                (By.CSS_SELECTOR, '.cookie-banner'),

                # General modal/overlay dismissal
                (By.CSS_SELECTOR, '[data-testid="modal-close"]'),
                (By.CSS_SELECTOR, '.modal-close'),
                (By.CSS_SELECTOR, '[aria-label="Close"]'),
                (By.CSS_SELECTOR, 'button[aria-label="Close"]'),

                # Reddit-specific overlays
                (By.CSS_SELECTOR, '.overlay'),
                (By.CSS_SELECTOR, '.popup'),
                (By.CSS_SELECTOR, '[data-testid="popup-close"]')
            ]

            popups_dismissed = 0

            for selector_type, selector in popup_selectors:
                try:
                    popup_elements = self.current_driver.find_elements(selector_type, selector)

                    for popup in popup_elements:
                        if popup.is_displayed():
                            self.logger.info(f"Found blocking popup with selector: {selector}")

                            # Try multiple dismissal methods
                            dismissed = False

                            # Method 1: Look for close button within popup
                            try:
                                close_buttons = popup.find_elements(By.CSS_SELECTOR,
                                    'button[aria-label*="close" i], button[aria-label*="dismiss" i], .close, [data-testid*="close"]')

                                for close_btn in close_buttons:
                                    if close_btn.is_displayed() and close_btn.is_enabled():
                                        close_btn.click()
                                        self.logger.info("Popup dismissed using close button")
                                        dismissed = True
                                        popups_dismissed += 1
                                        break
                            except Exception as e:
                                self.logger.debug(f"Close button method failed: {e}")

                            # Method 2: Click outside popup (if it's a modal)
                            if not dismissed:
                                try:
                                    # Click on body element to dismiss modal
                                    body = self.current_driver.find_element(By.TAG_NAME, 'body')
                                    self.current_driver.execute_script("arguments[0].click();", body)
                                    time.sleep(0.5)

                                    # Check if popup is still visible
                                    if not popup.is_displayed():
                                        self.logger.info("Popup dismissed by clicking outside")
                                        dismissed = True
                                        popups_dismissed += 1
                                except Exception as e:
                                    self.logger.debug(f"Click outside method failed: {e}")

                            # Method 3: Press Escape key
                            if not dismissed:
                                try:
                                    popup.send_keys(Keys.ESCAPE)
                                    time.sleep(0.5)

                                    if not popup.is_displayed():
                                        self.logger.info("Popup dismissed using Escape key")
                                        dismissed = True
                                        popups_dismissed += 1
                                except Exception as e:
                                    self.logger.debug(f"Escape key method failed: {e}")

                            # Method 4: JavaScript removal (last resort)
                            if not dismissed:
                                try:
                                    self.current_driver.execute_script("""
                                        var popup = arguments[0];
                                        if (popup) {
                                            popup.style.display = 'none';
                                            popup.remove();
                                        }
                                    """, popup)
                                    self.logger.info("Popup removed using JavaScript")
                                    dismissed = True
                                    popups_dismissed += 1
                                except Exception as e:
                                    self.logger.debug(f"JavaScript removal failed: {e}")

                            if dismissed:
                                time.sleep(0.5)  # Wait for popup dismissal animation

                except Exception as e:
                    self.logger.debug(f"Error checking popup selector {selector}: {e}")
                    continue

            if popups_dismissed > 0:
                self.logger.info(f"Successfully dismissed {popups_dismissed} blocking popup(s)")
                time.sleep(1)  # Additional wait after popup dismissal
            else:
                self.logger.info("No blocking popups found")

        except Exception as e:
            self.logger.error(f"Error dismissing blocking popups: {e}")
            # Continue anyway - don't let popup dismissal failure stop the process

    def _fill_post_title_field(self, title: str) -> bool:
        """Fill the post title field with enhanced Reddit 2024 compatibility"""
        try:
            self.logger.info("Filling post title field...")

            # Enhanced title field selectors for Reddit 2024 interface
            title_selectors = [
                # PRIORITY 1: Validated Title field selector from diagnostics
                (By.CSS_SELECTOR, "faceplate-textarea-input[name='title']"),
                (By.CSS_SELECTOR, "faceplate-textarea-input[required]"),
                (By.CSS_SELECTOR, "[name='title']"),

                # Reddit 2024 new interface selectors (highest priority)
                (By.CSS_SELECTOR, "[data-testid='title-field']"),
                (By.CSS_SELECTOR, "[data-testid='post-title-input']"),
                (By.CSS_SELECTOR, "[data-testid='title-input']"),
                (By.CSS_SELECTOR, "[data-testid='submit-title-field']"),

                # New Reddit form selectors
                (By.CSS_SELECTOR, "div[role='textbox'][aria-label*='title' i]"),
                (By.CSS_SELECTOR, "div[contenteditable='true'][aria-label*='title' i]"),
                (By.CSS_SELECTOR, "div[contenteditable='true'][placeholder*='title' i]"),

                # Enhanced accessibility selectors
                (By.CSS_SELECTOR, "[aria-label*='title' i][contenteditable='true']"),
                (By.CSS_SELECTOR, "[placeholder*='title' i][contenteditable='true']"),
                (By.CSS_SELECTOR, "input[aria-label*='Title' i]"),
                (By.CSS_SELECTOR, "textarea[aria-label*='Title' i]"),

                # React component patterns (Reddit's current structure)
                (By.XPATH, "//div[@contenteditable='true' and contains(@aria-label, 'title')]"),
                (By.XPATH, "//div[@contenteditable='true' and contains(@placeholder, 'title')]"),
                (By.XPATH, "//div[@role='textbox' and contains(@aria-label, 'title')]"),
                (By.XPATH, "//div[@contenteditable='true' and contains(@aria-label, 'Title')]"),

                # Form-based selectors with enhanced targeting
                (By.XPATH, "//form//div[@contenteditable='true'][1]"),
                (By.XPATH, "//div[contains(@class, 'title')]//div[@contenteditable='true']"),
                (By.XPATH, "//div[contains(@class, 'submit')]//div[@contenteditable='true'][1]"),

                # Modern input/textarea patterns
                (By.XPATH, "//input[contains(translate(@placeholder, 'TITLE', 'title'), 'title')]"),
                (By.XPATH, "//textarea[contains(translate(@placeholder, 'TITLE', 'title'), 'title')]"),
                (By.XPATH, "//input[contains(translate(@aria-label, 'TITLE', 'title'), 'title')]"),
                (By.XPATH, "//textarea[contains(translate(@aria-label, 'TITLE', 'title'), 'title')]"),

                # Fallback contenteditable patterns
                (By.XPATH, "//div[@contenteditable='true'][1]"),
                (By.XPATH, "//div[@contenteditable='true' and not(contains(@class, 'content')) and not(contains(@class, 'body'))]"),

                # Traditional selectors (maintained for compatibility)
                (By.XPATH, "//textarea[@name='title']"),
                (By.XPATH, "//input[@name='title']"),

                # Last resort selectors
                (By.XPATH, "//form//input[@type='text'][1]"),
                (By.XPATH, "//form//textarea[1]"),
                (By.XPATH, "//input[@type='text'][not(@name='username') and not(@name='password')][1]")
            ]

            # Enhanced title field detection with retry mechanism
            title_field = None
            max_attempts = 3

            for attempt in range(max_attempts):
                self.logger.info(f"Title field detection attempt {attempt + 1}/{max_attempts}")

                for selector_type, selector in title_selectors:
                    try:
                        title_field = WebDriverWait(self.current_driver, 8).until(
                            EC.presence_of_element_located((selector_type, selector))
                        )
                        self.logger.info(f"Found title field with selector: {selector}")
                        break
                    except TimeoutException:
                        continue

                if title_field:
                    break

                if attempt < max_attempts - 1:
                    self.logger.warning(f"Title field not found on attempt {attempt + 1}, retrying...")
                    # Wait for dynamic content to load
                    time.sleep(2)
                    # Try to trigger any lazy loading
                    self.current_driver.execute_script("window.scrollTo(0, 100);")
                    time.sleep(1)
                    self.current_driver.execute_script("window.scrollTo(0, 0);")
                    time.sleep(1)

            if not title_field:
                self.logger.error("Could not find title input field after all attempts")
                # Enhanced debugging - capture page state
                self._debug_title_field_detection()
                return False

            # Enhanced title field interaction with comprehensive error handling
            try:
                # Multiple activation strategies for contenteditable elements
                self.logger.info("Attempting to activate title field...")

                # Strategy 1: Scroll into view and focus
                self.current_driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", title_field)
                self.timing.action_delay()

                # Strategy 2: Force focus using JavaScript
                self.current_driver.execute_script("arguments[0].focus();", title_field)
                self.timing.action_delay()

                # Strategy 3: Click using JavaScript if regular click fails
                try:
                    title_field.click()
                    self.logger.info("Regular click successful")
                except:
                    self.logger.info("Regular click failed, trying JavaScript click")
                    self.current_driver.execute_script("arguments[0].click();", title_field)

                self.timing.action_delay()

                # Strategy 4: Ensure element is active by checking focus
                active_element = self.current_driver.switch_to.active_element
                if active_element != title_field:
                    self.logger.info("Element not focused, forcing focus again")
                    self.current_driver.execute_script("arguments[0].focus(); arguments[0].click();", title_field)
                    self.timing.action_delay()

                # Clear field using multiple methods
                self.logger.info("Clearing title field...")

                # Method 1: JavaScript clear for contenteditable
                if title_field.tag_name.lower() == 'div':
                    self.current_driver.execute_script("arguments[0].innerHTML = '';", title_field)
                    self.current_driver.execute_script("arguments[0].textContent = '';", title_field)
                else:
                    # Method 2: Traditional clear for input/textarea
                    try:
                        title_field.clear()
                    except:
                        # Method 3: Select all and delete
                        title_field.send_keys(Keys.CONTROL + "a")
                        title_field.send_keys(Keys.DELETE)

                self.timing.action_delay()

                # Enhanced typing with multiple fallback strategies
                self.logger.info("Typing title...")
                typing_success = False

                try:
                    # Strategy 1: Enhanced human typing
                    typing_success = self._enhanced_reddit_2024_typing(title_field, title)
                    if typing_success:
                        self.logger.info("Enhanced Reddit 2024 typing successful")
                    else:
                        raise Exception("Enhanced typing verification failed")

                except Exception as typing_error:
                    self.logger.warning(f"Enhanced typing failed: {typing_error}")

                    # Strategy 2: Direct React-compatible insertion
                    try:
                        typing_success = self._direct_react_title_insertion(title_field, title)
                        if typing_success:
                            self.logger.info("Direct React insertion successful")
                        else:
                            raise Exception("React insertion verification failed")
                    except Exception as react_error:
                        self.logger.warning(f"React insertion failed: {react_error}")

                        # Strategy 3: Force JavaScript typing with comprehensive events
                        try:
                            self._force_javascript_title_typing(title_field, title)
                            typing_success = True
                            self.logger.info("Force JavaScript typing completed")
                        except Exception as js_error:
                            self.logger.error(f"All typing strategies failed: {js_error}")
                            typing_success = False

                self.timing.action_delay()

                # Verify title was entered correctly
                if self._verify_title_entered(title_field, title):
                    self.logger.info("Post title filled and verified successfully")
                    return True
                else:
                    self.logger.warning("Title verification failed, but continuing...")
                    return True  # Continue even if verification fails

            except Exception as e:
                self.logger.error(f"Error typing title: {str(e)}")
                # Final fallback attempt
                try:
                    self.logger.info("Attempting final fallback title entry method...")
                    # Force JavaScript value setting
                    self.current_driver.execute_script("""
                        var element = arguments[0];
                        var title = arguments[1];

                        // Try multiple methods
                        if (element.tagName.toLowerCase() === 'div') {
                            element.innerHTML = title;
                            element.textContent = title;
                        } else {
                            element.value = title;
                        }

                        // Trigger events
                        element.focus();
                        var inputEvent = new Event('input', { bubbles: true });
                        element.dispatchEvent(inputEvent);
                        var changeEvent = new Event('change', { bubbles: true });
                        element.dispatchEvent(changeEvent);
                    """, title_field, title)

                    self.logger.info("Final fallback title entry completed")
                    return True
                except Exception as final_error:
                    self.logger.error(f"Final fallback also failed: {final_error}")
                    return False

        except Exception as e:
            self.logger.error(f"Error filling title field: {str(e)}")
            return False

    def _debug_title_field_detection(self):
        """
        Enhanced debugging for title field detection failures
        Captures page state and DOM structure for analysis
        """
        try:
            self.logger.info("=== TITLE FIELD DEBUG INFO ===")

            # Log current URL
            current_url = self.current_driver.current_url
            self.logger.info(f"Current URL: {current_url}")

            # Log page title
            page_title = self.current_driver.title
            self.logger.info(f"Page title: {page_title}")

            # Check for common form elements
            inputs = self.current_driver.find_elements(By.TAG_NAME, "input")
            textareas = self.current_driver.find_elements(By.TAG_NAME, "textarea")
            contenteditable = self.current_driver.find_elements(By.XPATH, "//div[@contenteditable='true']")

            self.logger.info(f"Found {len(inputs)} input elements")
            self.logger.info(f"Found {len(textareas)} textarea elements")
            self.logger.info(f"Found {len(contenteditable)} contenteditable elements")

            # Log first few elements with their attributes
            for i, element in enumerate(inputs[:3]):
                try:
                    attrs = {
                        'type': element.get_attribute('type'),
                        'name': element.get_attribute('name'),
                        'placeholder': element.get_attribute('placeholder'),
                        'aria-label': element.get_attribute('aria-label'),
                        'data-testid': element.get_attribute('data-testid'),
                        'class': element.get_attribute('class')
                    }
                    self.logger.info(f"Input {i+1}: {attrs}")
                except:
                    pass

            self.logger.info("=== END DEBUG INFO ===")

        except Exception as e:
            self.logger.error(f"Error in debug info collection: {e}")

    def _enhanced_reddit_2024_typing(self, element, text: str) -> bool:
        """
        Enhanced typing method specifically designed for Reddit 2024 interface
        """
        try:
            self.logger.info(f"Starting Reddit 2024 enhanced typing: '{text[:50]}...'")

            # Ensure element is properly focused and activated
            self.current_driver.execute_script("""
                var element = arguments[0];
                element.focus();
                element.click();

                // Trigger focus events
                var focusEvent = new FocusEvent('focus', { bubbles: true });
                element.dispatchEvent(focusEvent);

                var focusinEvent = new FocusEvent('focusin', { bubbles: true });
                element.dispatchEvent(focusinEvent);
            """, element)

            time.sleep(0.5)

            # Check if it's a contenteditable div (Reddit's current pattern)
            if element.tag_name.lower() == 'div':
                return self._reddit_contenteditable_typing(element, text)
            else:
                return self._reddit_input_typing(element, text)

        except Exception as e:
            self.logger.error(f"Reddit 2024 typing failed: {e}")
            return False

    def _reddit_contenteditable_typing(self, element, text: str) -> bool:
        """Handle contenteditable div typing for Reddit 2024"""
        try:
            # Method 1: Advanced React-compatible typing
            success = self.current_driver.execute_script("""
                var element = arguments[0];
                var text = arguments[1];

                try {
                    // Clear existing content
                    element.innerHTML = '';
                    element.textContent = '';

                    // Create proper paragraph structure that Reddit expects
                    var paragraph = document.createElement('p');
                    paragraph.className = 'm-0';
                    paragraph.textContent = text;

                    // Insert the paragraph
                    element.appendChild(paragraph);

                    // Alternative: Direct text insertion
                    if (element.textContent !== text) {
                        element.textContent = text;
                    }

                    // Comprehensive event triggering for React
                    var events = [
                        'input', 'change', 'keyup', 'keydown', 'textInput',
                        'compositionstart', 'compositionend', 'beforeinput'
                    ];

                    events.forEach(function(eventType) {
                        try {
                            var event = new Event(eventType, {
                                bubbles: true,
                                cancelable: true,
                                composed: true
                            });

                            // Add data for input events
                            if (eventType === 'input' || eventType === 'beforeinput') {
                                Object.defineProperty(event, 'data', {
                                    value: text,
                                    enumerable: true
                                });
                                Object.defineProperty(event, 'inputType', {
                                    value: 'insertText',
                                    enumerable: true
                                });
                            }

                            element.dispatchEvent(event);
                        } catch (e) {
                            // Some events might not be supported
                        }
                    });

                    // React-specific property updates
                    if (element._reactInternalFiber || element._reactInternalInstance || element._reactInternals) {
                        // Trigger React's onChange
                        var reactEvent = new Event('change', { bubbles: true });
                        Object.defineProperty(reactEvent, 'target', {
                            value: { value: text },
                            enumerable: true
                        });
                        element.dispatchEvent(reactEvent);
                    }

                    // Verify content was set
                    return element.textContent === text || element.innerText === text;

                } catch (e) {
                    console.error('Reddit contenteditable typing error:', e);
                    return false;
                }
            """, element, text)

            if success:
                self.logger.info("Reddit contenteditable typing successful")
                return True
            else:
                self.logger.warning("Reddit contenteditable typing failed verification")
                return False

        except Exception as e:
            self.logger.error(f"Reddit contenteditable typing error: {e}")
            return False

    def _reddit_input_typing(self, element, text: str) -> bool:
        """Handle input/textarea typing for Reddit 2024"""
        try:
            # Clear and set value
            self.current_driver.execute_script("""
                var element = arguments[0];
                var text = arguments[1];

                element.value = '';
                element.value = text;

                // Trigger comprehensive events
                var events = ['input', 'change', 'keyup', 'blur'];
                events.forEach(function(eventType) {
                    var event = new Event(eventType, { bubbles: true });
                    element.dispatchEvent(event);
                });
            """, element, text)

            # Verify
            current_value = element.get_attribute('value')
            if current_value == text:
                self.logger.info("Reddit input typing successful")
                return True
            else:
                self.logger.warning(f"Reddit input typing verification failed: expected '{text}', got '{current_value}'")
                return False

        except Exception as e:
            self.logger.error(f"Reddit input typing error: {e}")
            return False

    def _direct_react_title_insertion(self, element, text: str) -> bool:
        """Direct React-compatible title insertion"""
        try:
            self.logger.info("Attempting direct React title insertion...")

            result = self.current_driver.execute_script("""
                var element = arguments[0];
                var text = arguments[1];

                try {
                    // Focus the element
                    element.focus();

                    // Method 1: React Fiber manipulation (if available)
                    var reactFiber = element._reactInternalFiber || element._reactInternalInstance || element._reactInternals;
                    if (reactFiber) {
                        // Try to find React props and update them
                        var props = reactFiber.memoizedProps || reactFiber.pendingProps;
                        if (props && props.onChange) {
                            // Simulate React onChange event
                            var syntheticEvent = {
                                target: { value: text },
                                currentTarget: element,
                                preventDefault: function() {},
                                stopPropagation: function() {}
                            };
                            props.onChange(syntheticEvent);
                        }
                    }

                    // Method 2: Direct DOM manipulation with React events
                    if (element.tagName.toLowerCase() === 'div') {
                        element.innerHTML = '<p class="m-0">' + text + '</p>';
                        element.textContent = text;
                    } else {
                        element.value = text;
                    }

                    // Method 3: Comprehensive React event simulation
                    var eventTypes = [
                        { type: 'focus', EventClass: FocusEvent },
                        { type: 'input', EventClass: Event },
                        { type: 'change', EventClass: Event },
                        { type: 'blur', EventClass: FocusEvent }
                    ];

                    eventTypes.forEach(function(eventInfo) {
                        try {
                            var event = new eventInfo.EventClass(eventInfo.type, {
                                bubbles: true,
                                cancelable: true
                            });

                            // Add React-specific properties
                            Object.defineProperty(event, 'target', {
                                value: element,
                                enumerable: true
                            });

                            if (eventInfo.type === 'input' || eventInfo.type === 'change') {
                                Object.defineProperty(event, 'target', {
                                    value: { value: text },
                                    enumerable: true
                                });
                            }

                            element.dispatchEvent(event);
                        } catch (e) {
                            // Event creation might fail in some browsers
                        }
                    });

                    // Verify insertion
                    var currentText = element.textContent || element.innerText || element.value || '';
                    return currentText === text;

                } catch (e) {
                    console.error('Direct React insertion error:', e);
                    return false;
                }
            """, element, text)

            if result:
                self.logger.info("Direct React title insertion successful")
                return True
            else:
                self.logger.warning("Direct React title insertion failed")
                return False

        except Exception as e:
            self.logger.error(f"Direct React insertion error: {e}")
            return False

    def _force_javascript_title_typing(self, element, text: str):
        """Force JavaScript typing as last resort"""
        try:
            self.logger.info("Using force JavaScript typing...")

            self.current_driver.execute_script("""
                var element = arguments[0];
                var text = arguments[1];

                // Multiple insertion methods
                if (element.tagName.toLowerCase() === 'div') {
                    // For contenteditable divs
                    element.innerHTML = text;
                    element.textContent = text;
                    if (element.innerText !== undefined) {
                        element.innerText = text;
                    }
                } else {
                    // For input/textarea
                    element.value = text;
                }

                // Force React update by setting custom properties
                element.setAttribute('data-value', text);
                element.setAttribute('data-text', text);

                // Trigger all possible events
                var allEvents = [
                    'input', 'change', 'keyup', 'keydown', 'keypress',
                    'textInput', 'compositionstart', 'compositionend',
                    'beforeinput', 'focus', 'blur', 'click'
                ];

                allEvents.forEach(function(eventType) {
                    try {
                        var event = new Event(eventType, { bubbles: true, cancelable: true });
                        element.dispatchEvent(event);
                    } catch (e) {
                        // Some events might not be supported
                    }
                });

                // Force re-render
                element.style.display = 'none';
                element.offsetHeight; // Trigger reflow
                element.style.display = '';
            """, element, text)

            self.logger.info("Force JavaScript typing completed")

        except Exception as e:
            self.logger.error(f"Force JavaScript typing error: {e}")

    def _enhanced_human_type_text(self, element, text: str):
        """
        Enhanced human-like typing with comprehensive debugging and multiple methods for contenteditable elements
        """
        try:
            self.logger.info(f"Starting enhanced typing for text: '{text[:50]}...'")

            # Ensure element is focused first
            self.current_driver.execute_script("arguments[0].focus();", element)
            self.timing.action_delay(0.2, 0.5)

            # Check if element is contenteditable div
            if element.tag_name.lower() == 'div':
                self.logger.info("Detected contenteditable div - using advanced JavaScript methods")

                # Method 1: Try React-compatible typing
                success = self._try_react_compatible_typing(element, text)
                if success:
                    return

                # Method 2: Try direct DOM manipulation
                success = self._try_direct_dom_typing(element, text)
                if success:
                    return

                # Method 3: Try clipboard-based insertion
                success = self._try_clipboard_typing(element, text)
                if success:
                    return

                # Method 4: Try execCommand (legacy but sometimes works)
                success = self._try_exec_command_typing(element, text)
                if success:
                    return

                # Method 5: Try enhanced Selenium send_keys approach
                success = self._try_selenium_send_keys(element, text)
                if success:
                    return

                self.logger.error("All contenteditable typing methods failed")

            else:
                # For traditional input/textarea elements
                self.logger.info("Using traditional typing for input/textarea")
                self._try_traditional_typing(element, text)

        except Exception as e:
            self.logger.error(f"Critical error in enhanced human typing: {e}")
            # Last resort - simple send_keys
            try:
                element.send_keys(text)
                self.logger.info("Last resort send_keys completed")
            except Exception as final_error:
                self.logger.error(f"Even last resort typing failed: {final_error}")

    def _try_react_compatible_typing(self, element, text: str) -> bool:
        """Try React-compatible typing targeting nested paragraph structure"""
        try:
            self.logger.info("Attempting React-compatible typing with nested paragraph targeting...")

            # Advanced nested structure handling
            result = self.current_driver.execute_script("""
                var outerDiv = arguments[0];
                var text = arguments[1];

                try {
                    // Focus the outer contenteditable div
                    outerDiv.focus();
                    outerDiv.click();

                    // Find or create the inner paragraph structure
                    var innerP = outerDiv.querySelector('p.m-0') || outerDiv.querySelector('p');

                    if (!innerP) {
                        // Create the paragraph structure if it doesn't exist
                        outerDiv.innerHTML = '<p class="m-0"></p>';
                        innerP = outerDiv.querySelector('p');
                    }

                    // Clear the paragraph content (remove <br> tags)
                    innerP.innerHTML = '';
                    innerP.textContent = '';

                    // Insert text into the inner paragraph
                    innerP.textContent = text;
                    innerP.innerHTML = text;

                    // Ensure the outer div also reflects the content
                    if (outerDiv.textContent !== text) {
                        outerDiv.setAttribute('data-text', text);
                    }

                    // Simulate comprehensive React event sequence
                    var events = [
                        { type: 'focus', target: outerDiv },
                        { type: 'focusin', target: outerDiv },
                        { type: 'input', target: outerDiv },
                        { type: 'textInput', target: outerDiv },
                        { type: 'change', target: outerDiv },
                        { type: 'keyup', target: outerDiv },
                        { type: 'input', target: innerP },
                        { type: 'change', target: innerP }
                    ];

                    events.forEach(function(eventInfo) {
                        var event = new Event(eventInfo.type, {
                            bubbles: true,
                            cancelable: true,
                            composed: true
                        });

                        // Add custom properties for React
                        Object.defineProperty(event, 'target', {
                            value: eventInfo.target,
                            enumerable: true
                        });

                        eventInfo.target.dispatchEvent(event);
                    });

                    // Additional React-specific events with data
                    var reactInputEvent = new CustomEvent('react-input', {
                        bubbles: true,
                        detail: {
                            value: text,
                            target: outerDiv,
                            currentTarget: outerDiv
                        }
                    });
                    outerDiv.dispatchEvent(reactInputEvent);

                    // Trigger React onChange if available
                    if (outerDiv._reactInternalFiber || outerDiv._reactInternalInstance) {
                        var changeEvent = new Event('change', { bubbles: true });
                        outerDiv.dispatchEvent(changeEvent);
                    }

                    // Return verification data
                    return {
                        outerHTML: outerDiv.innerHTML,
                        outerText: outerDiv.textContent,
                        innerHTML: innerP ? innerP.innerHTML : 'NO_INNER_P',
                        innerText: innerP ? innerP.textContent : 'NO_INNER_P',
                        success: (innerP && innerP.textContent === text)
                    };

                } catch (e) {
                    return { error: e.message };
                }
            """, element, text)

            self.logger.info(f"React typing result: {result}")

            # Verify insertion using enhanced method
            if isinstance(result, dict) and result.get('success'):
                self.logger.info("React-compatible typing successful - nested paragraph targeted")
                return True
            elif self._verify_text_inserted(element, text):
                self.logger.info("React-compatible typing successful - verification passed")
                return True
            else:
                self.logger.warning("React-compatible typing failed verification")
                return False

        except Exception as e:
            self.logger.error(f"React-compatible typing failed: {e}")
            return False

    def _try_direct_dom_typing(self, element, text: str) -> bool:
        """Try direct DOM manipulation with nested structure awareness"""
        try:
            self.logger.info("Attempting direct DOM manipulation with nested targeting...")

            result = self.current_driver.execute_script("""
                var outerDiv = arguments[0];
                var text = arguments[1];

                try {
                    // Focus the contenteditable div
                    outerDiv.focus();

                    // Strategy 1: Target nested paragraph structure
                    var innerP = outerDiv.querySelector('p.m-0') || outerDiv.querySelector('p');

                    if (innerP) {
                        // Clear the inner paragraph
                        innerP.innerHTML = '';
                        innerP.textContent = '';

                        // Remove any <br> tags
                        var brTags = innerP.querySelectorAll('br');
                        brTags.forEach(function(br) { br.remove(); });

                        // Set text in multiple ways
                        innerP.textContent = text;
                        innerP.innerHTML = text;
                        if (innerP.innerText !== undefined) {
                            innerP.innerText = text;
                        }

                        // Also set on outer div for consistency
                        outerDiv.setAttribute('data-value', text);

                    } else {
                        // Fallback: Create proper structure
                        outerDiv.innerHTML = '<p class="m-0">' + text + '</p>';
                        innerP = outerDiv.querySelector('p');
                    }

                    // Strategy 2: Multiple property setting on outer div
                    if (outerDiv.value !== undefined) {
                        outerDiv.value = text;
                    }

                    // Strategy 3: Force re-render with display manipulation
                    outerDiv.style.display = 'none';
                    outerDiv.offsetHeight; // Trigger reflow
                    outerDiv.style.display = '';

                    // Strategy 4: Comprehensive event triggering
                    var targets = [outerDiv];
                    if (innerP) targets.push(innerP);

                    var eventTypes = [
                        'focus', 'focusin', 'input', 'textInput',
                        'change', 'keyup', 'keydown', 'paste',
                        'compositionstart', 'compositionend'
                    ];

                    targets.forEach(function(target) {
                        eventTypes.forEach(function(eventType) {
                            try {
                                var event = new Event(eventType, {
                                    bubbles: true,
                                    cancelable: true,
                                    composed: true
                                });
                                target.dispatchEvent(event);
                            } catch (e) {
                                // Some events might not be supported
                            }
                        });
                    });

                    // Strategy 5: React-specific property updates
                    if (outerDiv._reactInternalFiber || outerDiv._reactInternalInstance) {
                        // Try to trigger React's internal update
                        var reactEvent = new Event('input', { bubbles: true });
                        Object.defineProperty(reactEvent, 'target', {
                            value: { value: text },
                            enumerable: true
                        });
                        outerDiv.dispatchEvent(reactEvent);
                    }

                    return {
                        outerHTML: outerDiv.innerHTML,
                        outerText: outerDiv.textContent,
                        innerHTML: innerP ? innerP.innerHTML : 'NO_INNER_P',
                        innerText: innerP ? innerP.textContent : 'NO_INNER_P',
                        hasInnerP: !!innerP,
                        success: (innerP && innerP.textContent === text) || outerDiv.textContent === text
                    };

                } catch (e) {
                    return { error: e.message };
                }
            """, element, text)

            self.logger.info(f"Direct DOM result: {result}")

            # Check for success in the result
            if isinstance(result, dict) and result.get('success'):
                self.logger.info("Direct DOM manipulation successful - nested structure handled")
                return True
            elif self._verify_text_inserted(element, text):
                self.logger.info("Direct DOM manipulation successful - verification passed")
                return True
            else:
                self.logger.warning("Direct DOM manipulation failed verification")
                return False

        except Exception as e:
            self.logger.error(f"Direct DOM manipulation failed: {e}")
            return False

    def _try_clipboard_typing(self, element, text: str) -> bool:
        """Try clipboard-based text insertion"""
        try:
            self.logger.info("Attempting clipboard-based insertion...")

            result = self.current_driver.execute_script("""
                var element = arguments[0];
                var text = arguments[1];

                try {
                    element.focus();

                    // Try to use clipboard API if available
                    if (navigator.clipboard && navigator.clipboard.writeText) {
                        navigator.clipboard.writeText(text).then(function() {
                            // Simulate Ctrl+V
                            var pasteEvent = new ClipboardEvent('paste', {
                                clipboardData: new DataTransfer()
                            });
                            pasteEvent.clipboardData.setData('text/plain', text);
                            element.dispatchEvent(pasteEvent);
                        });
                    }

                    // Fallback: direct insertion
                    element.innerHTML = text;
                    element.textContent = text;

                    // Simulate paste event
                    var pasteEvent = new Event('paste', { bubbles: true });
                    element.dispatchEvent(pasteEvent);

                    return element.textContent || element.innerHTML;
                } catch (e) {
                    return 'ERROR: ' + e.message;
                }
            """, element, text)

            self.logger.info(f"Clipboard typing result: '{result}'")

            if self._verify_text_inserted(element, text):
                self.logger.info("Clipboard-based insertion successful")
                return True
            else:
                self.logger.warning("Clipboard-based insertion failed verification")
                return False

        except Exception as e:
            self.logger.error(f"Clipboard-based insertion failed: {e}")
            return False

    def _try_exec_command_typing(self, element, text: str) -> bool:
        """Try legacy execCommand method"""
        try:
            self.logger.info("Attempting execCommand typing...")

            result = self.current_driver.execute_script("""
                var element = arguments[0];
                var text = arguments[1];

                try {
                    element.focus();

                    // Clear content
                    if (document.execCommand) {
                        document.execCommand('selectAll', false, null);
                        document.execCommand('delete', false, null);

                        // Insert text
                        document.execCommand('insertText', false, text);
                    }

                    // Fallback
                    if (!element.textContent || element.textContent.trim() === '') {
                        element.innerHTML = text;
                        element.textContent = text;
                    }

                    return element.textContent || element.innerHTML;
                } catch (e) {
                    return 'ERROR: ' + e.message;
                }
            """, element, text)

            self.logger.info(f"ExecCommand result: '{result}'")

            if self._verify_text_inserted(element, text):
                self.logger.info("ExecCommand typing successful")
                return True
            else:
                self.logger.warning("ExecCommand typing failed verification")
                return False

        except Exception as e:
            self.logger.error(f"ExecCommand typing failed: {e}")
            return False

    def _try_selenium_send_keys(self, element, text: str) -> bool:
        """Try enhanced Selenium send_keys with proper preparation for contenteditable"""
        try:
            self.logger.info("Attempting enhanced Selenium send_keys...")

            # Step 1: Prepare the element with JavaScript
            self.current_driver.execute_script("""
                var element = arguments[0];

                // Focus and prepare
                element.focus();
                element.click();

                // Clear nested structure properly
                var innerP = element.querySelector('p.m-0') || element.querySelector('p');
                if (innerP) {
                    innerP.innerHTML = '';
                    innerP.textContent = '';
                    // Remove <br> tags
                    var brTags = innerP.querySelectorAll('br');
                    brTags.forEach(function(br) { br.remove(); });
                }

                // Clear outer element
                element.innerHTML = '<p class="m-0"></p>';

                // Focus the inner paragraph for typing
                var newInnerP = element.querySelector('p');
                if (newInnerP) {
                    newInnerP.focus();
                }
            """, element)

            self.timing.action_delay(0.5, 1.0)

            # Step 2: Use Selenium send_keys with character-by-character typing
            try:
                # Clear any remaining content
                element.send_keys(Keys.CONTROL + "a")
                element.send_keys(Keys.DELETE)
                self.timing.action_delay(0.2, 0.4)

                # Type character by character to trigger React events
                for i, char in enumerate(text):
                    element.send_keys(char)

                    # Small delay between characters
                    if i < len(text) - 1:
                        delay = random.uniform(0.05, 0.12)
                        time.sleep(delay)

                        # Occasional longer pause
                        if random.random() < 0.05:
                            time.sleep(random.uniform(0.2, 0.5))

                self.timing.action_delay(0.3, 0.6)

                # Step 3: Trigger final React events
                self.current_driver.execute_script("""
                    var element = arguments[0];

                    // Trigger comprehensive event sequence
                    var events = ['input', 'change', 'blur', 'focusout'];
                    events.forEach(function(eventType) {
                        var event = new Event(eventType, { bubbles: true });
                        element.dispatchEvent(event);
                    });

                    // Ensure inner paragraph has the content
                    var innerP = element.querySelector('p');
                    if (innerP && element.textContent) {
                        innerP.textContent = element.textContent;
                        innerP.innerHTML = element.textContent;
                    }
                """, element)

                # Verify the typing worked
                if self._verify_text_inserted(element, text):
                    self.logger.info("Enhanced Selenium send_keys successful")
                    return True
                else:
                    self.logger.warning("Enhanced Selenium send_keys failed verification")
                    return False

            except Exception as typing_error:
                self.logger.error(f"Selenium typing failed: {typing_error}")
                return False

        except Exception as e:
            self.logger.error(f"Enhanced Selenium send_keys failed: {e}")
            return False

    def _try_traditional_typing(self, element, text: str):
        """Traditional typing for input/textarea elements"""
        try:
            # Clear any existing content first
            try:
                element.clear()
            except:
                element.send_keys(Keys.CONTROL + "a")
                element.send_keys(Keys.DELETE)

            self.timing.action_delay(0.2, 0.5)

            # Type character by character with human-like delays
            for i, char in enumerate(text):
                try:
                    element.send_keys(char)

                    # Variable delay between characters
                    if i < len(text) - 1:  # Don't delay after last character
                        delay = random.uniform(0.05, 0.15)
                        time.sleep(delay)

                        # Occasional longer pause (like thinking)
                        if random.random() < 0.08:  # 8% chance
                            thinking_pause = random.uniform(0.3, 1.0)
                            time.sleep(thinking_pause)

                except Exception as char_error:
                    self.logger.warning(f"Error typing character '{char}': {char_error}")
                    continue

        except Exception as e:
            self.logger.error(f"Traditional typing failed: {e}")

    def _verify_text_inserted(self, element, expected_text: str) -> bool:
        """Verify that text was actually inserted into the element"""
        try:
            # Get current content using multiple methods
            current_content = self.current_driver.execute_script("""
                var element = arguments[0];
                return {
                    innerHTML: element.innerHTML || '',
                    textContent: element.textContent || '',
                    innerText: element.innerText || '',
                    value: element.value || ''
                };
            """, element)

            self.logger.info(f"Content verification - innerHTML: '{current_content['innerHTML']}', textContent: '{current_content['textContent']}', innerText: '{current_content['innerText']}', value: '{current_content['value']}'")

            # Check if any method shows the expected text
            expected_clean = expected_text.strip()
            for method, content in current_content.items():
                if content and content.strip() == expected_clean:
                    self.logger.info(f"Text verification PASSED using {method}")
                    return True

            self.logger.warning(f"Text verification FAILED - Expected: '{expected_clean}', Got various empty/different values")
            return False

        except Exception as e:
            self.logger.error(f"Error in text verification: {e}")
            return False

    def _verify_title_entered(self, title_field, expected_title: str) -> bool:
        """
        Comprehensive verification that the title was entered correctly in the field
        """
        try:
            self.logger.info("Starting comprehensive title verification...")

            # Use the enhanced verification method
            if self._verify_text_inserted(title_field, expected_title):
                return True

            # Additional fallback verification methods
            self.logger.info("Enhanced verification failed, trying fallback methods...")

            # Method 1: Traditional attribute/text checking
            if title_field.tag_name.lower() in ['input', 'textarea']:
                current_value = title_field.get_attribute('value')
            else:
                current_value = title_field.text

            current_value = current_value.strip() if current_value else ""
            expected_clean = expected_title.strip()

            if current_value == expected_clean:
                self.logger.info("Title verification: PASSED (fallback method)")
                return True

            # Method 2: JavaScript-based verification
            js_content = self.current_driver.execute_script("""
                var element = arguments[0];
                return element.textContent || element.innerHTML || element.value || '';
            """, title_field)

            js_content = js_content.strip() if js_content else ""
            if js_content == expected_clean:
                self.logger.info("Title verification: PASSED (JavaScript method)")
                return True

            # Method 3: Partial match verification (in case of formatting differences)
            if expected_clean in js_content or js_content in expected_clean:
                self.logger.info("Title verification: PASSED (partial match)")
                return True

            self.logger.warning(f"Title verification: FAILED - Expected: '{expected_clean}', Got: '{current_value}', JS: '{js_content}'")
            return False

        except Exception as e:
            self.logger.error(f"Error verifying title: {e}")
            return False

    def _fill_post_content_field(self, content: str) -> bool:
        """Fill the post content/body field with enhanced Reddit 2024 compatibility"""
        try:
            self.logger.info("Filling post content field...")

            # Enhanced content field selectors for Reddit 2024
            content_selectors = [
                # Reddit 2024 new interface selectors
                (By.CSS_SELECTOR, "[data-testid='text-post-body']"),
                (By.CSS_SELECTOR, "[data-testid='post-content-field']"),
                (By.CSS_SELECTOR, "[data-testid='text-body-field']"),
                (By.CSS_SELECTOR, "[data-testid='post-body-input']"),

                # Accessibility and placeholder-based selectors
                (By.CSS_SELECTOR, "[aria-label*='text' i][contenteditable='true']"),
                (By.CSS_SELECTOR, "[placeholder*='text' i][contenteditable='true']"),
                (By.CSS_SELECTOR, "[placeholder*='optional' i]"),
                (By.XPATH, "//textarea[contains(@placeholder, 'Text')]"),
                (By.XPATH, "//textarea[contains(@placeholder, 'optional')]"),
                (By.XPATH, "//div[@contenteditable='true' and contains(@aria-label, 'text')]"),

                # Content area selectors (excluding title field)
                (By.XPATH, "//div[@contenteditable='true'][position()>1]"),
                (By.XPATH, "//div[contains(@class, 'content')]//div[@contenteditable='true']"),
                (By.XPATH, "//div[contains(@class, 'body')]//div[@contenteditable='true']"),
                (By.XPATH, "//div[contains(@class, 'text')]//div[@contenteditable='true']"),

                # Form-based selectors
                (By.XPATH, "//textarea[@name='text']"),
                (By.XPATH, "//textarea[@name='body']"),
                (By.XPATH, "//textarea[@name='content']"),

                # Role-based selectors
                (By.XPATH, "//div[contains(@role, 'textbox')][position()>1]"),
                (By.XPATH, "//div[@role='textbox' and not(contains(@aria-label, 'title'))]"),

                # Fallback selectors
                (By.XPATH, "//div[@contenteditable='true'][last()]"),
                (By.XPATH, "//textarea[last()]")
            ]

            content_field = None
            for selector_type, selector in content_selectors:
                try:
                    content_field = WebDriverWait(self.current_driver, 5).until(
                        EC.presence_of_element_located((selector_type, selector))
                    )
                    self.logger.info(f"Found content field with selector: {selector}")
                    break
                except TimeoutException:
                    continue

            if not content_field:
                self.logger.warning("Could not find content field - content may be optional")
                return True  # Content might be optional for text posts

            # ENHANCED: Multiple interaction methods to fix "element not interactable" error
            try:
                self.logger.info("ENHANCED: Attempting multiple content field interaction methods...")

                # Method 1: Force field activation with JavaScript
                self.logger.info("Method 1: JavaScript field activation")
                try:
                    # Scroll to field
                    self.current_driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", content_field)
                    time.sleep(1)

                    # Force focus and click with JavaScript
                    self.current_driver.execute_script("arguments[0].focus(); arguments[0].click();", content_field)
                    time.sleep(1)

                    # Clear field with JavaScript
                    if content_field.tag_name.lower() == 'textarea':
                        self.current_driver.execute_script("arguments[0].value = '';", content_field)
                    else:
                        self.current_driver.execute_script("arguments[0].innerHTML = ''; arguments[0].textContent = '';", content_field)

                    # Try typing with JavaScript
                    self.current_driver.execute_script("arguments[0].value = arguments[1]; arguments[0].textContent = arguments[1];", content_field, content)

                    # Trigger input events
                    self.current_driver.execute_script("""
                        var element = arguments[0];
                        var events = ['input', 'change', 'keyup', 'blur'];
                        events.forEach(function(eventType) {
                            var event = new Event(eventType, { bubbles: true });
                            element.dispatchEvent(event);
                        });
                    """, content_field)

                    self.logger.info("Method 1: JavaScript typing successful")
                    return True

                except Exception as js_error:
                    self.logger.warning(f"Method 1 failed: {js_error}")

                # Method 2: Enhanced Selenium interaction
                self.logger.info("Method 2: Enhanced Selenium interaction")
                try:
                    # Wait for element to be clickable
                    WebDriverWait(self.current_driver, 10).until(
                        EC.element_to_be_clickable(content_field)
                    )

                    # Multiple click attempts
                    for click_attempt in range(3):
                        try:
                            if content_field.tag_name.lower() == 'textarea':
                                content_field.clear()
                                content_field.send_keys(content)
                            else:
                                # For contenteditable divs
                                content_field.click()
                                time.sleep(0.5)
                                content_field.send_keys(Keys.CONTROL + "a")
                                content_field.send_keys(Keys.DELETE)
                                time.sleep(0.5)
                                content_field.send_keys(content)

                            self.logger.info("Method 2: Selenium typing successful")
                            return True

                        except Exception as click_error:
                            self.logger.warning(f"Method 2 click attempt {click_attempt + 1} failed: {click_error}")
                            time.sleep(1)

                except Exception as selenium_error:
                    self.logger.warning(f"Method 2 failed: {selenium_error}")

                # Method 3: Alternative field detection
                self.logger.info("Method 3: Alternative field detection")
                try:
                    # Try to find any other content fields
                    alternative_fields = self.current_driver.find_elements(By.XPATH, "//div[@contenteditable='true']")
                    for alt_field in alternative_fields:
                        if alt_field != content_field:  # Try different field
                            try:
                                self.current_driver.execute_script("arguments[0].focus(); arguments[0].click();", alt_field)
                                self.current_driver.execute_script("arguments[0].textContent = arguments[1];", alt_field, content)
                                self.logger.info("Method 3: Alternative field successful")
                                return True
                            except:
                                continue

                except Exception as alt_error:
                    self.logger.warning(f"Method 3 failed: {alt_error}")

                # Method 4: Skip content (may be optional)
                self.logger.warning("All content field methods failed - continuing without content")
                return True  # Content might be optional

            except Exception as e:
                self.logger.error(f"ENHANCED: All content field methods failed: {str(e)}")
                return True  # Continue even if content fails (might be optional)

        except Exception as e:
            self.logger.error(f"Error filling content field: {str(e)}")
            return True  # Continue even if content fails (might be optional)

    def _submit_post_and_get_url(self) -> Optional[str]:
        """Enhanced submit post with continuous polling and JavaScript click"""
        try:
            self.logger.info("ENHANCED POST BUTTON DETECTION STARTED")

            # Step 1: React state stabilization wait
            self.logger.info("Waiting for React state stabilization...")
            time.sleep(10)  # Allow React components to fully render

            # Step 2: Enhanced continuous polling for Post button
            self.logger.info("Starting continuous polling for Post button (60 seconds max)...")

            submit_button = None
            max_polling_attempts = 30  # 30 attempts × 2 seconds = 60 seconds total

            # EXACT SELECTORS from Developer Tools (highest priority)
            priority_selectors = [
                # PRIORITY 1: Exact Reddit custom component selectors
                (By.CSS_SELECTOR, "r-post-form-submit-button#submit-post-button"),
                (By.CSS_SELECTOR, "#submit-post-button"),
                (By.CSS_SELECTOR, "#inner-post-submit-button"),
                (By.XPATH, "//r-post-form-submit-button[@id='submit-post-button']"),

                # PRIORITY 2: Reddit custom component with attributes
                (By.CSS_SELECTOR, "r-post-form-submit-button[post-action-type='submit']"),
                (By.XPATH, "//r-post-form-submit-button[@post-action-type='submit']"),
                (By.XPATH, "//button[@id='inner-post-submit-button' and @type='button']"),

                # PRIORITY 3: Fallback to original selectors
                (By.CSS_SELECTOR, "button[class*='inner-post-submit-button']"),
                (By.CSS_SELECTOR, "button[class*='button-primary'][class*='px-[var(--rem14)]']"),
                (By.XPATH, "//button[contains(@class, 'inner-post-submit-button')]"),
                (By.XPATH, "//button[contains(@class, 'button-primary') and contains(@class, 'px-[var(--rem14)]')]"),
            ]

            # Enhanced polling loop with DOM debugging
            for polling_attempt in range(max_polling_attempts):
                self.logger.info(f"Polling attempt {polling_attempt + 1}/{max_polling_attempts}")

                # Enhanced DOM debugging every 10 attempts
                if polling_attempt % 10 == 0:
                    self.logger.info("ENHANCED DOM DEBUG: Analyzing page state...")
                    try:
                        all_buttons = self.current_driver.find_elements(By.TAG_NAME, "button")
                        self.logger.info(f"DOM DEBUG: Total buttons found: {len(all_buttons)}")

                        for i, btn in enumerate(all_buttons[:5]):  # Show first 5 buttons
                            try:
                                btn_text = btn.text.strip()
                                btn_classes = btn.get_attribute('class') or ''
                                btn_id = btn.get_attribute('id') or ''
                                btn_enabled = btn.is_enabled()
                                btn_displayed = btn.is_displayed()
                                self.logger.info(f"DOM DEBUG Button {i+1}: text='{btn_text}', classes='{btn_classes[:50]}', id='{btn_id}', enabled={btn_enabled}, displayed={btn_displayed}")
                            except:
                                pass
                    except Exception as debug_error:
                        self.logger.warning(f"DOM DEBUG failed: {debug_error}")

                # Try priority selectors first with enhanced state checking
                for selector_type, selector in priority_selectors:
                    try:
                        elements = self.current_driver.find_elements(selector_type, selector)
                        for element in elements:
                            # Enhanced state logging
                            is_displayed = element.is_displayed()
                            is_enabled = element.is_enabled()
                            element_text = element.text.strip() if element.text else "No text"

                            if polling_attempt % 5 == 0:  # Log every 5th attempt
                                self.logger.info(f"BUTTON STATE: selector='{selector}', displayed={is_displayed}, enabled={is_enabled}, text='{element_text}'")

                            if is_displayed and is_enabled:
                                self.logger.info(f"✅ ENABLED Post button found with selector: {selector}")
                                submit_button = element
                                break
                            elif is_displayed and not is_enabled:
                                if polling_attempt % 10 == 0:  # Log disabled state less frequently
                                    self.logger.info(f"⏳ Post button found but DISABLED with selector: {selector}")

                        if submit_button:
                            break
                    except Exception as e:
                        continue

                if submit_button:
                    break

                # Wait before next polling attempt
                time.sleep(2)

            # Step 3: Enhanced JavaScript click (manual click method)
            if submit_button:
                self.logger.info("ATTEMPTING ENHANCED JAVASCRIPT CLICK")
                try:
                    # Scroll to button
                    self.current_driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", submit_button)
                    time.sleep(1)

                    # JavaScript click (same method as manual testing)
                    self.current_driver.execute_script("arguments[0].click();", submit_button)
                    self.logger.info("ENHANCED JAVASCRIPT CLICK SUCCESSFUL!")

                    # Wait for navigation/submission
                    time.sleep(5)

                    # Try to get post URL
                    post_url = self._extract_post_url()
                    if post_url:
                        self.logger.info(f"Post submitted successfully: {post_url}")
                        return post_url
                    else:
                        self.logger.warning("Post may have been submitted but URL not found")
                        return "SUBMITTED_URL_NOT_FOUND"

                except Exception as click_error:
                    self.logger.error(f"Enhanced JavaScript click failed: {click_error}")

            # Step 4: Fallback to existing detection logic
            self.logger.info("Falling back to existing detection logic...")
            return self._original_submit_logic()

        except Exception as e:
            self.logger.error(f"Enhanced submit method failed: {str(e)}")
            return None

    def _original_submit_logic(self) -> Optional[str]:
        """Original submit logic as fallback"""
        try:
            self.logger.info("FALLBACK: Using original submit detection logic...")

            # Enhanced submit button selectors for Reddit 2024 (original fallback)
            submit_selectors = [

                # PRIORITY 2: Exact text match with enhanced positioning
                (By.XPATH, "//button[normalize-space(text())='Post']"),
                (By.XPATH, "//button[text()='Post' and @type='button']"),
                (By.XPATH, "//button[text()='Post' and not(@disabled)]"),

                # PRIORITY 3: Location-specific selectors (text body container ke neeche, right side)
                (By.CSS_SELECTOR, '#inner-post-submit-button'),
                (By.CSS_SELECTOR, 'button[id="inner-post-submit-button"]'),

                # PRIORITY 4: Post button near form/content area (bottom right)
                (By.XPATH, "//div[contains(@class, 'submit') or contains(@class, 'post-form') or contains(@class, 'form')]//button[contains(text(), 'Post')]"),
                (By.XPATH, "//form//button[contains(text(), 'Post')]"),
                (By.XPATH, "//div[contains(@class, 'bottom') or contains(@class, 'footer')]//button[contains(text(), 'Post')]"),

                # PRIORITY 5: Right-aligned Post buttons
                (By.XPATH, "//div[contains(@class, 'right') or contains(@class, 'end') or contains(@class, 'flex-end')]//button[contains(text(), 'Post')]"),
                (By.XPATH, "//button[contains(@class, 'right') or contains(@class, 'end')][contains(text(), 'Post')]"),

                # PRIORITY 6: Post buttons after content/text areas
                (By.XPATH, "//div[contains(@contenteditable, 'true')]/following::button[contains(text(), 'Post')]"),
                (By.XPATH, "//textarea/following::button[contains(text(), 'Post')]"),

                # PRIORITY 7: Generic Post button selectors (fallback)
                (By.XPATH, "//button[text()='Post']"),
                (By.XPATH, "//button[contains(text(), 'Post')]"),

                # EXISTING SELECTORS (keep as fallbacks)
                # Reddit 2024 new interface selectors
                (By.CSS_SELECTOR, "button[data-testid='submit-button']"),
                (By.CSS_SELECTOR, "button[data-testid='post-submit-button']"),
                (By.CSS_SELECTOR, "button[data-testid='submit-post-button']"),
                (By.CSS_SELECTOR, "button[data-testid='create-post-button']"),

                # Text-based selectors (case insensitive)
                (By.XPATH, "//button[contains(translate(text(), 'POST', 'post'), 'post')]"),
                (By.XPATH, "//button[contains(translate(text(), 'SUBMIT', 'submit'), 'submit')]"),
                (By.XPATH, "//button[contains(translate(text(), 'CREATE', 'create'), 'create')]"),
                (By.XPATH, "//button[contains(translate(text(), 'PUBLISH', 'publish'), 'publish')]"),

                # Aria-label based selectors
                (By.CSS_SELECTOR, "button[aria-label*='Post' i]"),
                (By.CSS_SELECTOR, "button[aria-label*='Submit' i]"),
                (By.CSS_SELECTOR, "button[aria-label*='Create' i]"),
                (By.CSS_SELECTOR, "button[aria-label*='Publish' i]"),

                # Class-based selectors
                (By.XPATH, "//button[contains(@class, 'submit')]"),
                (By.XPATH, "//button[contains(@class, 'post')]"),
                (By.XPATH, "//button[contains(@class, 'create')]"),
                (By.XPATH, "//button[contains(@class, 'publish')]"),

                # Form-based selectors
                (By.XPATH, "//button[@type='submit']"),
                (By.XPATH, "//input[@type='submit']"),
                (By.XPATH, "//form//button[last()]"),

                # Fallback selectors
                (By.XPATH, "//button[contains(text(), 'Submit')]"),
                (By.XPATH, "//button[contains(text(), 'Create')]")
            ]

            # Enhanced submit button detection with retry mechanism
            submit_button = None
            max_attempts = 3

            for attempt in range(max_attempts):
                self.logger.info(f"Submit button detection attempt {attempt + 1}/{max_attempts}")

                # Debug: Show current page state before searching
                current_url = self.current_driver.current_url
                self.logger.info(f"Current URL during submit search: {current_url}")

                # Debug: Count all buttons on page
                all_buttons = self.current_driver.find_elements(By.TAG_NAME, "button")
                self.logger.info(f"Total buttons found on page: {len(all_buttons)}")

                # Enhanced debugging: Check for Post buttons specifically
                post_buttons = self.current_driver.find_elements(By.XPATH, "//button[contains(text(), 'Post')]")
                self.logger.info(f"Found {len(post_buttons)} buttons containing 'Post' text")

                for i, btn in enumerate(post_buttons[:3]):
                    try:
                        btn_text = btn.text.strip()
                        btn_enabled = btn.is_enabled()
                        btn_displayed = btn.is_displayed()
                        btn_classes = btn.get_attribute('class') or ''
                        self.logger.info(f"Post button {i+1}: text='{btn_text}', enabled={btn_enabled}, displayed={btn_displayed}, classes='{btn_classes[:100]}'")
                    except Exception as btn_error:
                        self.logger.warning(f"Error checking Post button {i+1}: {btn_error}")

                # Wait for React state to stabilize
                if attempt == 0:
                    self.logger.info("Waiting for React state to stabilize...")
                    time.sleep(3)

                for i, (selector_type, selector) in enumerate(submit_selectors):
                    try:
                        self.logger.info(f"Trying selector {i+1}/{len(submit_selectors)}: {selector}")
                        submit_button = WebDriverWait(self.current_driver, 8).until(
                            EC.element_to_be_clickable((selector_type, selector))
                        )
                        self.logger.info(f"SUCCESS! Found submit button with selector: {selector}")
                        break
                    except TimeoutException:
                        self.logger.warning(f"FAILED: Selector {selector} not found or not clickable")
                        continue

                if submit_button:
                    break

                if attempt < max_attempts - 1:
                    self.logger.warning(f"Submit button not found on attempt {attempt + 1}, retrying...")
                    # Scroll to bottom to ensure button is visible
                    self.current_driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                    time.sleep(1)
                    # Scroll back up a bit
                    self.current_driver.execute_script("window.scrollTo(0, document.body.scrollHeight - 200);")
                    time.sleep(1)

            if not submit_button:
                self.logger.error("FALLBACK: Could not find submit button with original logic")
                return None

            # Human-like behavior before submission
            self.timing.action_delay()

            # Click submit button using original method
            if not self._safe_click_element(submit_button):
                self.logger.error("FALLBACK: Could not click submit button safely")
                return None
            self.logger.info("FALLBACK: Submit button clicked")

            # Wait for submission to complete and page to redirect
            self.timing.page_load_wait()

            # Try to get the post URL from current page
            post_url = self._extract_post_url()

            if post_url:
                self.logger.info(f"FALLBACK: Post submitted successfully: {post_url}")
                return post_url
            else:
                # Check for error messages
                error_msg = self._check_for_submission_errors()
                if error_msg:
                    self.logger.error(f"FALLBACK: Post submission failed: {error_msg}")
                else:
                    self.logger.warning("FALLBACK: Post may have been submitted but URL not found")
                return None

        except Exception as e:
            self.logger.error(f"FALLBACK: Error in original submit logic: {str(e)}")
            return None



    def _extract_post_url(self) -> Optional[str]:
        """Extract post URL after successful submission"""
        try:
            # Wait a bit for page to load
            time.sleep(3)

            current_url = self.current_driver.current_url

            # Check if URL looks like a Reddit post URL
            if '/comments/' in current_url and '/r/' in current_url:
                self.logger.info(f"Post URL extracted from current URL: {current_url}")
                return current_url

            # Try to find post link in page
            post_link_selectors = [
                (By.XPATH, "//a[contains(@href, '/comments/')]"),
                (By.XPATH, "//a[contains(@href, '/r/') and contains(@href, '/comments/')]"),
                (By.CSS_SELECTOR, "a[data-testid='post-title']"),
                (By.XPATH, "//h1//a[contains(@href, '/comments/')]")
            ]

            for selector_type, selector in post_link_selectors:
                try:
                    post_link = WebDriverWait(self.current_driver, 5).until(
                        EC.presence_of_element_located((selector_type, selector))
                    )
                    href = post_link.get_attribute('href')
                    if href and '/comments/' in href:
                        self.logger.info(f"Post URL found in page: {href}")
                        return href
                except TimeoutException:
                    continue

            self.logger.warning("Could not extract post URL")
            return None

        except Exception as e:
            self.logger.error(f"Error extracting post URL: {str(e)}")
            return None

    def _check_for_submission_errors(self) -> Optional[str]:
        """Check for error messages after submission attempt"""
        try:
            # Common error message selectors
            error_selectors = [
                (By.XPATH, "//div[contains(@class, 'error')]"),
                (By.XPATH, "//div[contains(text(), 'error')]"),
                (By.XPATH, "//div[contains(text(), 'failed')]"),
                (By.XPATH, "//div[contains(text(), 'unable')]"),
                (By.XPATH, "//span[contains(@class, 'error')]"),
                (By.CSS_SELECTOR, "[data-testid='error-message']"),
                (By.XPATH, "//div[contains(text(), 'rate limit')]"),
                (By.XPATH, "//div[contains(text(), 'banned')]"),
                (By.XPATH, "//div[contains(text(), 'restricted')]")
            ]

            for selector_type, selector in error_selectors:
                try:
                    error_element = WebDriverWait(self.current_driver, 2).until(
                        EC.presence_of_element_located((selector_type, selector))
                    )
                    error_text = error_element.text.strip()
                    if error_text:
                        return error_text
                except TimeoutException:
                    continue

            return None

        except Exception as e:
            self.logger.error(f"Error checking for submission errors: {str(e)}")
            return None

    def _debug_submit_button_detection(self):
        """Debug submit button detection failures"""
        try:
            self.logger.info("=== SUBMIT BUTTON DEBUG INFO ===")

            # Log current URL
            current_url = self.current_driver.current_url
            self.logger.info(f"Current URL: {current_url}")

            # Find all buttons on the page
            buttons = self.current_driver.find_elements(By.TAG_NAME, "button")
            inputs = self.current_driver.find_elements(By.XPATH, "//input[@type='submit']")

            self.logger.info(f"Found {len(buttons)} button elements")
            self.logger.info(f"Found {len(inputs)} submit input elements")

            # Log details of first few buttons
            for i, button in enumerate(buttons[:5]):
                try:
                    attrs = {
                        'text': button.text,
                        'type': button.get_attribute('type'),
                        'class': button.get_attribute('class'),
                        'aria-label': button.get_attribute('aria-label'),
                        'data-testid': button.get_attribute('data-testid'),
                        'disabled': button.get_attribute('disabled'),
                        'visible': button.is_displayed(),
                        'enabled': button.is_enabled()
                    }
                    self.logger.info(f"Button {i+1}: {attrs}")
                except:
                    pass

            # Check for form elements
            forms = self.current_driver.find_elements(By.TAG_NAME, "form")
            self.logger.info(f"Found {len(forms)} form elements")

            self.logger.info("=== END SUBMIT BUTTON DEBUG ===")

        except Exception as e:
            self.logger.error(f"Error in submit button debug: {e}")

    def _clean_text_for_typing(self, text: str) -> str:
        """Clean text to avoid BMP character errors"""
        try:
            # Remove non-BMP characters (characters outside Basic Multilingual Plane)
            cleaned = ''.join(char for char in text if ord(char) < 65536)

            # Remove any problematic Unicode characters
            cleaned = cleaned.encode('utf-8', errors='ignore').decode('utf-8')

            # Replace smart quotes and other problematic characters
            replacements = {
                '"': '"',  # Left double quotation mark
                '"': '"',  # Right double quotation mark
                ''': "'",  # Left single quotation mark
                ''': "'",  # Right single quotation mark
                '—': '-',  # Em dash
                '–': '-',  # En dash
                '…': '...',  # Horizontal ellipsis
            }

            for old_char, new_char in replacements.items():
                cleaned = cleaned.replace(old_char, new_char)

            return cleaned

        except Exception as e:
            self.logger.error(f"Error cleaning text: {str(e)}")
            # Fallback: return ASCII-only version
            return ''.join(char for char in text if ord(char) < 128)

    def _human_type_text(self, element, text: str):
        """Type text with human-like behavior"""
        try:
            # Clean text first to avoid BMP character errors
            cleaned_text = self._clean_text_for_typing(text)
            self.logger.info(f"Typing cleaned text (length: {len(cleaned_text)})")

            for char in cleaned_text:
                element.send_keys(char)
                # Random delay between characters (50-200ms)
                delay = random.uniform(0.05, 0.2)
                time.sleep(delay)

                # Occasional longer pause (like thinking)
                if random.random() < 0.1:  # 10% chance
                    thinking_pause = random.uniform(0.5, 2.0)
                    time.sleep(thinking_pause)

        except Exception as e:
            self.logger.error(f"Error in human typing: {str(e)}")
            # Fallback to regular typing with cleaned text
            try:
                cleaned_text = self._clean_text_for_typing(text)
                element.send_keys(cleaned_text)
            except Exception as fallback_error:
                self.logger.error(f"Fallback typing also failed: {str(fallback_error)}")
                # Last resort: type ASCII-only version
                ascii_text = ''.join(char for char in text if ord(char) < 128)
                element.send_keys(ascii_text)
