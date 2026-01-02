"""
Commenting Activities Coordinator for Reddit Automation Bot
Manages commenting workflows, timing between comments, and activity tracking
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
from reddit_bot.reddit_automation.comment_manager import CommentManager
from reddit_bot.ai_content.gpt_manager import GPTManager
from reddit_bot.ai_content.content_generator import ContentGenerator
from reddit_bot.human_behavior.timing import TimingManager

# Additional imports for direct browser automation
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, NoSuchElementException


class CommentingActivities:
    """
    Manages commenting workflow, handles timing between comments, and tracks activity
    """
    
    def __init__(self):
        """
        Initialize Commenting Activities Coordinator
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
        self.total_comments_attempted = 0
        self.total_comments_successful = 0
        self.total_comments_failed = 0
        
        # Account management
        self.current_account = None
        self.current_driver = None
        self.current_login_manager = None
        self.current_comment_manager = None
        
        # Timing configuration
        self.min_comment_delay = 120  # 2 minutes minimum between comments
        self.max_comment_delay = 300  # 5 minutes maximum between comments
        self.posts_per_subreddit = 3  # Number of posts to comment on per subreddit
        
    def execute_commenting_session(self, account: Dict, subreddits: List[str]) -> Dict:
        """
        Execute complete commenting session for an account
        
        Args:
            account (Dict): Account information {'email': str, 'password': str}
            subreddits (List[str]): List of subreddit names to comment in
            
        Returns:
            Dict: Session results with success/failure tracking
        """
        try:
            self.logger.info(f"Starting commenting session for account: {account['email']}")
            
            # Initialize session tracking
            session_start = datetime.now()
            self.current_session = {
                'account': account['email'],
                'start_time': session_start,
                'subreddits': subreddits,
                'comments_attempted': 0,
                'comments_successful': 0,
                'comments_failed': 0,
                'posts_found': 0,
                'errors': [],
                'comment_details': []
            }
            
            # Step 1: Initialize browser and login
            if not self._initialize_account_session(account):
                self.current_session['status'] = 'FAILED'
                self.current_session['error'] = 'Failed to initialize account session'
                return self.current_session
            
            # Step 2: Execute commenting for each subreddit
            for subreddit in subreddits:
                try:
                    self.logger.info(f"Finding posts to comment on in r/{subreddit}")
                    
                    # Find posts in subreddit
                    posts = self.current_comment_manager.find_posts_to_comment(subreddit, self.posts_per_subreddit)
                    
                    if not posts:
                        self.logger.warning(f"No posts found in r/{subreddit}")
                        self.current_session['errors'].append(f"No posts found in r/{subreddit}")
                        continue
                    
                    self.current_session['posts_found'] += len(posts)
                    self.logger.info(f"Found {len(posts)} posts to comment on in r/{subreddit}")
                    
                    # Comment on each found post
                    for i, post in enumerate(posts):
                        try:
                            comment_result = self._create_comment_for_post(post, subreddit)
                            
                            if comment_result['success']:
                                self.current_session['comments_successful'] += 1
                                self.total_comments_successful += 1
                                self.logger.info(f"Successfully commented on post in r/{subreddit}")
                            else:
                                self.current_session['comments_failed'] += 1
                                self.total_comments_failed += 1
                                self.current_session['errors'].append(comment_result['error'])
                                self.logger.error(f"Failed to comment on post in r/{subreddit}: {comment_result['error']}")
                            
                            self.current_session['comments_attempted'] += 1
                            self.total_comments_attempted += 1
                            self.current_session['comment_details'].append(comment_result)
                            
                            # Human-like delay between comments
                            if i < len(posts) - 1:  # Don't delay after last comment in subreddit
                                delay = random.uniform(self.min_comment_delay, self.max_comment_delay)
                                self.logger.info(f"Waiting {delay/60:.1f} minutes before next comment...")
                                time.sleep(delay)
                            
                        except Exception as e:
                            self.logger.error(f"Error commenting on post in r/{subreddit}: {str(e)}")
                            self.current_session['comments_failed'] += 1
                            self.current_session['errors'].append(str(e))
                            self.current_session['comment_details'].append({
                                'subreddit': subreddit,
                                'success': False,
                                'error': str(e),
                                'timestamp': datetime.now()
                            })
                    
                    # Delay between subreddits
                    if subreddit != subreddits[-1]:  # Don't delay after last subreddit
                        subreddit_delay = random.uniform(600, 1200)  # 10-20 minutes between subreddits
                        self.logger.info(f"Waiting {subreddit_delay/60:.1f} minutes before next subreddit...")
                        time.sleep(subreddit_delay)
                    
                except Exception as e:
                    self.logger.error(f"Error processing subreddit r/{subreddit}: {str(e)}")
                    self.current_session['errors'].append(f"Error in r/{subreddit}: {str(e)}")
            
            # Step 3: Finalize session
            session_end = datetime.now()
            self.current_session['end_time'] = session_end
            self.current_session['duration'] = (session_end - session_start).total_seconds()
            self.current_session['status'] = 'COMPLETED'
            
            # Calculate success rate
            if self.current_session['comments_attempted'] > 0:
                success_rate = (self.current_session['comments_successful'] / self.current_session['comments_attempted']) * 100
                self.current_session['success_rate'] = success_rate
            else:
                self.current_session['success_rate'] = 0
            
            self.session_results.append(self.current_session.copy())
            
            # Enhanced session completion logging
            self.logger.info(f"=" * 80)
            self.logger.info(f"COMMENTING SESSION COMPLETED")
            self.logger.info(f"Account: {self.current_session['account']}")
            self.logger.info(f"Session Duration: {self.current_session['duration']:.1f} seconds")
            self.logger.info(f"Comments Attempted: {self.current_session['comments_attempted']}")
            self.logger.info(f"Comments Successful: {self.current_session['comments_successful']}")
            self.logger.info(f"Comments Failed: {self.current_session['comments_failed']}")
            self.logger.info(f"Success Rate: {self.current_session['success_rate']:.1f}%")

            # Log individual post results with timing
            for i, result in enumerate(self.current_session['comment_details'], 1):
                status = "SUCCESS" if result['success'] else "FAILED"
                post_title = result['post_title'][:40]
                duration = result.get('duration', 0)
                click_duration = result.get('click_duration', 0)
                submit_duration = result.get('submit_duration', 0)

                self.logger.info(f"Post {i}: {status} - {post_title}")
                self.logger.info(f"  Total: {duration:.1f}s | Click: {click_duration:.1f}s | Submit: {submit_duration:.1f}s")

                if not result['success']:
                    self.logger.info(f"  Error: {result.get('error', 'Unknown error')}")

            # Log timing between posts
            if len(self.current_session['comment_details']) > 1:
                self.logger.info(f"Post Navigation Timing:")
                for i in range(1, len(self.current_session['comment_details'])):
                    prev_time = self.current_session['comment_details'][i-1]['timestamp']
                    curr_time = self.current_session['comment_details'][i]['timestamp']
                    gap = (curr_time - prev_time).total_seconds()
                    self.logger.info(f"  Post {i} to Post {i+1}: {gap:.1f}s gap")

            self.logger.info(f"=" * 80)

            return self.current_session
            
        except Exception as e:
            self.logger.error(f"Critical error in commenting session: {str(e)}")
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
            
            # Initialize comment manager
            self.current_comment_manager = CommentManager(self.current_driver, account['email'])
            self.current_account = account
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error initializing account session: {str(e)}")
            return False
    
    def _create_comment_for_post(self, post: Dict, subreddit: str) -> Dict:
        """Create and submit comment for specific post with enhanced logging"""
        try:
            comment_start = datetime.now()
            post_title = post['title'][:50]

            # Set current post context (CRITICAL FIX)
            self.current_post = post

            self.logger.info(f"=" * 80)
            self.logger.info(f"STARTING COMMENT PROCESS FOR POST")
            self.logger.info(f"Post Title: {post_title}")
            self.logger.info(f"Subreddit: r/{subreddit}")
            self.logger.info(f"Post URL: {post.get('url', 'No URL')}")
            self.logger.info(f"Timestamp: {comment_start.strftime('%H:%M:%S')}")
            self.logger.info(f"=" * 80)

            # Navigate to post if URL is available
            if post.get('url'):
                self.logger.info(f"Post: {post_title} - Navigating to post URL")
                self.current_driver.get(post['url'])
                self.timing.page_load_wait()
                self.logger.info(f"Post: {post_title} - Navigation completed")

            # STEP 1: Find comment section FIRST (before generating AI content)
            self.logger.info(f"Post: {post_title} - Searching for comment section...")
            click_start_time = datetime.now()

            if not self._click_comment_icon():
                click_duration = (datetime.now() - click_start_time).total_seconds()
                self.logger.error(f"Post: {post_title} - Comment section not found after {click_duration:.1f}s")
                return {
                    'subreddit': subreddit,
                    'post_title': post['title'],
                    'success': False,
                    'error': 'Comment section not accessible',
                    'timestamp': comment_start,
                    'click_duration': click_duration
                }

            click_duration = (datetime.now() - click_start_time).total_seconds()
            self.logger.info(f"Post: {post_title} - Comment section found and opened in {click_duration:.1f}s")

            # STEP 2: Generate AI comment AFTER confirming comment section is accessible
            self.logger.info(f"Post: {post_title} - Generating AI comment...")

            comment_text = self.current_comment_manager.generate_comment_for_post(
                post['title'],
                post.get('content', '')
            )

            if not comment_text:
                self.logger.error(f"Post: {post_title} - Failed to generate comment text")
                return {
                    'subreddit': subreddit,
                    'post_title': post['title'],
                    'success': False,
                    'error': 'Failed to generate comment',
                    'timestamp': comment_start,
                    'click_duration': click_duration
                }

            self.logger.info(f"Post: {post_title} - Comment generated successfully ({len(comment_text)} chars)")
            self.logger.info(f"Post: {post_title} - Comment preview: {comment_text[:100]}...")

            click_duration = (datetime.now() - click_start_time).total_seconds()
            self.logger.info(f"Post: {post_title} - Comment icon interaction completed in {click_duration:.1f}s")

            # STEP 3: Submit comment (comment section already opened)
            self.logger.info(f"Post: {post_title} - Starting comment submission...")
            submit_start_time = datetime.now()

            if not self.current_comment_manager.submit_comment(comment_text):
                submit_duration = (datetime.now() - submit_start_time).total_seconds()
                self.logger.error(f"Post: {post_title} - Comment submission failed after {submit_duration:.1f}s")
                return {
                    'subreddit': subreddit,
                    'post_title': post['title'],
                    'success': False,
                    'error': 'Failed to submit comment',
                    'timestamp': comment_start,
                    'comment': comment_text,
                    'click_duration': click_duration,
                    'submit_duration': submit_duration
                }

            comment_end = datetime.now()
            total_duration = (comment_end - comment_start).total_seconds()
            submit_duration = (datetime.now() - submit_start_time).total_seconds()

            self.logger.info(f"Post: {post_title} - Comment submitted successfully in {submit_duration:.1f}s")
            self.logger.info(f"Post: {post_title} - TOTAL PROCESS COMPLETED in {total_duration:.1f}s")
            self.logger.info(f"=" * 80)

            return {
                'subreddit': subreddit,
                'post_title': post['title'],
                'success': True,
                'comment': comment_text,
                'timestamp': comment_start,
                'duration': total_duration,
                'click_duration': click_duration,
                'submit_duration': submit_duration
            }

        except Exception as e:
            post_title = post.get('title', 'Unknown')[:50] if post else 'Unknown'
            self.logger.error(f"Post: {post_title} - CRITICAL ERROR: {str(e)}")
            self.logger.error(f"=" * 80)
            return {
                'subreddit': subreddit,
                'post_title': post.get('title', 'Unknown'),
                'success': False,
                'error': str(e),
                'timestamp': datetime.now()
            }

    def _click_comment_icon(self) -> bool:
        """
        Direct comment interaction system - finds and clicks actual comment button

        Strategy:
        1. Verify we're on correct post page (not comment thread)
        2. Find actual comment action button (not navigation links)
        3. Click to open comment input dialog
        4. Verify dialog opens successfully

        Returns:
            bool: True if comment input dialog is accessible, False otherwise
        """
        try:
            # Get current post context
            if not hasattr(self, 'current_post') or not self.current_post:
                self.logger.error("CRITICAL: No current_post context available")
                return False

            current_post = self.current_post
            post_title = current_post.get('title', 'Unknown Post')[:50]

            self.logger.info(f"=" * 80)
            self.logger.info(f"DIRECT COMMENT INTERACTION START")
            self.logger.info(f"Post: {post_title}")
            self.logger.info(f"Strategy: Verify Page → Find Comment Button → Click → Verify Dialog")
            self.logger.info(f"=" * 80)
            interaction_start = datetime.now()

            # STEP 1: Verify current URL and page state
            current_url = self.current_driver.current_url
            self.logger.info(f"Post: {post_title} - Current URL: {current_url}")

            # Ensure we're on main post page (not comment thread)
            if '/comment/' in current_url:
                self.logger.warning(f"Post: {post_title} - On comment thread, navigating back to main post...")
                main_post_url = current_post.get('url', '')
                if main_post_url:
                    self.current_driver.get(main_post_url)
                    self.timing.page_load_wait()
                    self.logger.info(f"Post: {post_title} - Navigated back to main post")
                    current_url = self.current_driver.current_url
                    self.logger.info(f"Post: {post_title} - New URL: {current_url}")

            # STEP 2: Find actual comment action button
            self.logger.info(f"Post: {post_title} - STEP 1: Searching for COMMENT ACTION BUTTON...")
            button_search_start = datetime.now()

            comment_button = self._find_direct_comment_button()
            button_search_duration = (datetime.now() - button_search_start).total_seconds()

            if not comment_button:
                self.logger.error(f"Post: {post_title} - Comment action button NOT FOUND after {button_search_duration:.1f}s")
                self._log_page_diagnostic_info()
                return False

            self.logger.info(f"Post: {post_title} - Comment action button FOUND in {button_search_duration:.1f}s")

            # STEP 3: Click comment action button
            self.logger.info(f"Post: {post_title} - STEP 2: Clicking comment action button...")
            click_start = datetime.now()

            # Store URL before click to monitor changes
            url_before_click = self.current_driver.current_url

            if not self._execute_click_with_fallback(comment_button, "comment-action"):
                click_duration = (datetime.now() - click_start).total_seconds()
                self.logger.error(f"Post: {post_title} - Comment button click FAILED after {click_duration:.1f}s")
                return False

            click_duration = (datetime.now() - click_start).total_seconds()
            self.logger.info(f"Post: {post_title} - Comment button clicked in {click_duration:.1f}s")

            # STEP 4: Check if URL changed (indicates navigation instead of dialog)
            url_after_click = self.current_driver.current_url
            if url_after_click != url_before_click:
                self.logger.warning(f"Post: {post_title} - URL CHANGED after click!")
                self.logger.warning(f"Post: {post_title} - Before: {url_before_click}")
                self.logger.warning(f"Post: {post_title} - After: {url_after_click}")
                self.logger.warning(f"Post: {post_title} - This indicates navigation link was clicked, not action button")

            # STEP 5: Wait 45 seconds and click comment button again (user requested)
            self.logger.info(f"Post: {post_title} - Waiting 45 seconds before second click...")
            time.sleep(45)

            self.logger.info(f"Post: {post_title} - Performing second click on comment button...")
            second_click_start = datetime.now()

            if not self._execute_click_with_fallback(comment_button, "second-comment-action"):
                second_click_duration = (datetime.now() - second_click_start).total_seconds()
                self.logger.warning(f"Post: {post_title} - Second comment button click FAILED after {second_click_duration:.1f}s")
            else:
                second_click_duration = (datetime.now() - second_click_start).total_seconds()
                self.logger.info(f"Post: {post_title} - Second comment button clicked in {second_click_duration:.1f}s")

            # STEP 5: Wait for input dialog to appear
            self.logger.info(f"Post: {post_title} - STEP 3: Waiting 3s for comment input dialog...")
            time.sleep(3)

            # STEP 6: Verify input dialog is visible
            dialog_check_start = datetime.now()
            dialog_visible, input_element = self._check_comment_input_dialog_visible()
            dialog_check_duration = (datetime.now() - dialog_check_start).total_seconds()

            total_duration = (datetime.now() - interaction_start).total_seconds()

            if dialog_visible:
                self.logger.info(f"Post: {post_title} - SUCCESS: Comment input dialog OPENED in {dialog_check_duration:.1f}s")
                self.logger.info(f"Post: {post_title} - SUCCESS: Total interaction completed in {total_duration:.1f}s")
                self.logger.info(f"Post: {post_title} - Dialog element type: {input_element.tag_name}")
                self.logger.info(f"=" * 80)
                return True
            else:
                self.logger.error(f"Post: {post_title} - FAILED: Input dialog NOT VISIBLE after {dialog_check_duration:.1f}s")
                self.logger.error(f"Post: {post_title} - FAILED: Total interaction time: {total_duration:.1f}s")
                self._log_page_diagnostic_info()
                self.logger.error(f"=" * 80)
                return False

        except Exception as e:
            post_title = getattr(self, 'current_post', {}).get('title', 'Unknown')[:50] if hasattr(self, 'current_post') else 'Unknown'
            self.logger.error(f"Post: {post_title} - CRITICAL ERROR in direct comment interaction: {str(e)}")
            self.logger.error(f"=" * 80)
            return False
    def _find_comment_icon_for_current_post(self):
        """
        Find comment icon specifically for the current post being processed

        Returns:
            WebElement: Comment icon element for current post, None if not found
        """
        try:
            if not self.current_post:
                self.logger.error("No current post context available")
                return None

            post_title = self.current_post.get('title', '')[:30]

            # Strategy 1: Find comment icon within current post container
            post_container_selectors = [
                f"//article[contains(., '{post_title}')]",
                "//article[contains(@data-testid, 'post')]",
                "//div[contains(@data-testid, 'post-container')]",
                "//div[contains(@class, 'Post')]"
            ]

            for container_selector in post_container_selectors:
                try:
                    # Find post container first
                    post_container = self.current_driver.find_element(By.XPATH, container_selector)

                    # Look for comment action button within this specific post
                    comment_selectors_within_post = [
                        # EXACT Reddit comment action button selectors (from screenshot)
                        ".//button[@data-post-click-location='comments-button']",
                        ".//button[@name='comments-action-button']",

                        # Reddit specific data attributes
                        ".//button[contains(@data-post-click-location, 'comment')]",
                        ".//button[contains(@name, 'comment') and contains(@name, 'action')]",
                        ".//*[@data-post-click-location='comments-button']",
                        ".//*[@name='comments-action-button']",

                        # Aria-label based selectors
                        ".//button[contains(@aria-label, 'Comment')]",
                        ".//button[contains(@aria-label, 'comment')]",

                        # Text-based selectors for buttons only
                        ".//button[contains(text(), 'Comment')]",
                        ".//span[text()='Comment']//parent::button",
                        ".//span[contains(text(), 'comment')]//parent::button",

                        # Class-based selectors for buttons
                        ".//button[contains(@class, 'comment')]",
                        ".//div[contains(@class, 'comment-button')]//button",
                        ".//div[contains(@class, 'comment-action')]//button",

                        # Data attribute selectors
                        ".//button[contains(@data-testid, 'comment')]",
                        ".//button[contains(@data-click-id, 'comment')]",
                        ".//button[contains(@data-action, 'comment')]",

                        # Generic button fallback
                        ".//button[contains(text(), 'comment')]",
                        ".//button[contains(@*, 'comment')]",

                        # LAST RESORT: Navigation links (these are wrong but kept for fallback)
                        ".//a[contains(@href, '/comments/')]"
                    ]

                    for comment_selector in comment_selectors_within_post:
                        try:
                            comment_element = post_container.find_element(By.XPATH, comment_selector)
                            if comment_element.is_displayed():
                                self.logger.info(f"Found comment icon for post: {post_title}")
                                return comment_element
                        except:
                            continue

                except:
                    continue

            # Strategy 2: Fallback to general comment icon search
            self.logger.warning(f"Post-specific search failed, using fallback for: {post_title}")
            return self._find_general_comment_icon()

        except Exception as e:
            self.logger.error(f"Error finding comment icon for current post: {str(e)}")
            return None

    def _find_general_comment_icon(self):
        """
        Fallback method to find any available comment icon

        Returns:
            WebElement: Comment icon element, None if not found
        """
        try:
            comment_icon_selectors = [
                # EXACT Reddit comment action button selectors (from screenshot analysis)
                # Fixed: Reddit comment buttons are <a> tags, not <button> tags
                "//a[@data-post-click-location='comments-button']",       # Primary selector (FIXED)
                "//a[@name='comments-action-button']",                    # Secondary selector (FIXED)

                # Reddit 2024 comment button patterns (both a and button tags)
                "//a[contains(@data-post-click-location, 'comment')]",
                "//a[contains(@name, 'comment') and contains(@name, 'action')]",
                "//button[contains(@data-post-click-location, 'comment')]",
                "//button[contains(@name, 'comment') and contains(@name, 'action')]",

                # Aria-label based selectors (both a and button tags)
                "//a[contains(@aria-label, 'Comment')]",
                "//a[contains(@aria-label, 'comment')]",
                "//button[contains(@aria-label, 'Comment')]",
                "//button[contains(@aria-label, 'comment')]",

                # Text-based selectors for comment buttons
                "//button[contains(text(), 'Comment')]",
                "//span[text()='Comment']//parent::button",
                "//span[contains(text(), 'comment')]//parent::button",

                # Class-based selectors
                "//button[contains(@class, 'comment')]",
                "//div[contains(@class, 'comment-button')]//button",
                "//div[contains(@class, 'comment-action')]//button",

                # Data attribute selectors (Reddit specific)
                "//button[contains(@data-testid, 'comment')]",
                "//button[contains(@data-click-id, 'comment')]",
                "//button[contains(@data-action, 'comment')]",
                "//*[@data-post-click-location='comments-button']",
                "//*[@name='comments-action-button']",

                # SVG icon selectors within buttons
                "//button[.//*[name()='svg']]//ancestor-or-self::*[contains(@aria-label, 'comment')]",

                # Generic button selectors with comment text
                "//button[contains(text(), 'comment')]",
                "//button[contains(@*, 'comment')]",

                # FALLBACK: Navigation links (last resort - these are wrong but kept for compatibility)
                "//a[contains(@href, '/comments/')]"
            ]

            for selector in comment_icon_selectors:
                try:
                    from selenium.webdriver.support.ui import WebDriverWait
                    from selenium.webdriver.support import expected_conditions as EC
                    from selenium.webdriver.common.by import By
                    from selenium.common.exceptions import TimeoutException

                    comment_icon = WebDriverWait(self.current_driver, 2).until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )
                    self.logger.info(f"Found general comment icon with selector: {selector}")
                    return comment_icon
                except TimeoutException:
                    continue

            self.logger.error("No comment icon found with any selector")
            return None

        except Exception as e:
            self.logger.error(f"Error in general comment icon search: {str(e)}")
            return None

    def _execute_click_with_fallback(self, element, click_type="") -> bool:
        """
        Execute click with JavaScript fallback for intercepted clicks

        Args:
            element: WebElement to click
            click_type: String identifier for logging (e.g., "first", "second")

        Returns:
            bool: True if click successful, False otherwise
        """
        try:
            if not element:
                self.logger.error(f"Cannot execute {click_type} click: element is None")
                return False

            # Scroll element to center of viewport
            self.current_driver.execute_script(
                "arguments[0].scrollIntoView({block: 'center', inline: 'center'});",
                element
            )
            time.sleep(1)

            # Try normal click first
            try:
                if hasattr(self, 'mouse') and self.mouse:
                    self.mouse.human_like_mouse_path(element)
                    self.timing.action_delay()

                element.click()
                self.logger.info(f"{click_type.capitalize()} click successful")
                return True

            except Exception as click_error:
                # Fallback to JavaScript click
                self.logger.warning(f"{click_type.capitalize()} click intercepted, using JavaScript fallback")
                self.current_driver.execute_script("arguments[0].click();", element)
                self.logger.info(f"{click_type.capitalize()} click successful via JavaScript")
                return True

        except Exception as e:
            self.logger.error(f"Error executing {click_type} click: {str(e)}")
            return False

    def _check_comment_input_dialog_visible(self) -> tuple:
        """
        Check if comment input dialog is visible after clicking comment icon

        Returns:
            tuple: (bool: dialog_visible, WebElement: input_element or None)
        """
        try:
            post_title = self.current_post.get('title', 'Unknown')[:30] if self.current_post else 'Unknown'

            # Enhanced selectors for comment input dialog/field
            input_dialog_selectors = [
                # Primary comment input selectors
                "//textarea[contains(@placeholder, 'Add a comment')]",
                "//textarea[contains(@placeholder, 'What are your thoughts')]",
                "//div[@contenteditable='true' and contains(@placeholder, 'comment')]",
                "//div[@contenteditable='true' and contains(@placeholder, 'Add a comment')]",
                "//div[@contenteditable='true' and contains(@placeholder, 'Join the conversation')]",

                # Alternative input selectors
                "//input[contains(@placeholder, 'Add a comment')]",
                "//input[contains(@placeholder, 'comment')]",
                "//textarea[contains(@aria-label, 'comment')]",
                "//div[@contenteditable='true' and contains(@aria-label, 'comment')]",

                # Form-based selectors
                "//form[contains(@class, 'comment')]//textarea",
                "//form[contains(@class, 'comment')]//div[@contenteditable='true']",

                # Class-based selectors
                "//textarea[contains(@class, 'comment-input')]",
                "//div[contains(@class, 'comment-input') and @contenteditable='true']",
                "//div[contains(@class, 'comment-textarea')]",

                # Generic contenteditable
                "//div[contains(@contenteditable, 'true')]",
                "//textarea[contains(@name, 'text')]"
            ]

            for selector in input_dialog_selectors:
                try:
                    element = self.current_driver.find_element(By.XPATH, selector)

                    if element.is_displayed() and element.is_enabled():
                        self.logger.info(f"Post: {post_title} - Input dialog found: {selector[:50]}...")
                        return True, element

                except Exception:
                    continue

            self.logger.info(f"Post: {post_title} - Input dialog not visible")
            return False, None

        except Exception as e:
            post_title = self.current_post.get('title', 'Unknown')[:30] if self.current_post else 'Unknown'
            self.logger.error(f"Post: {post_title} - Error checking input dialog: {str(e)}")
            return False, None

    def _find_direct_comment_button(self):
        """
        Find direct comment action button that opens input dialog (not navigation links)

        Returns:
            WebElement: Direct comment action button, None if not found
        """
        try:
            post_title = self.current_post.get('title', 'Unknown')[:30] if self.current_post else 'Unknown'

            # SCREENSHOT-BASED selectors - exact elements from user's screenshot
            direct_comment_selectors = [
                # TIER 1: EXACT SCREENSHOT SELECTORS (highest priority) - FIXED TO USE <a> TAGS
                "//a[@data-post-click-location='comments-button' and @name='comments-action-button']",
                "//a[@data-post-click-location='comments-button'][@name='comments-action-button']",
                "//a[contains(text(), 'Go to comments')]",
                "//a[contains(text(), 'comments') and @data-post-click-location]",

                # TIER 2: Screenshot-derived patterns - FIXED TO USE <a> TAGS
                "//a[@data-post-click-location='comments-button']",
                "//a[@name='comments-action-button']",
                "//a[contains(@data-post-click-location, 'comments-button')]",
                "//a[contains(@name, 'comments-action-button')]",

                # TIER 3: Text patterns from screenshot
                "//button[contains(text(), 'Go to comments')]",
                "//button[contains(text(), 'comments') and not(contains(@href, '/comments/'))]",
                "//span[contains(text(), 'Go to comments')]//parent::button",
                "//span[contains(text(), 'comments')]//parent::button[not(contains(@href, '/comments/'))]",

                # TIER 4: Modern Reddit comment action buttons
                "//button[contains(@aria-label, 'Add a comment')]",
                "//button[contains(@aria-label, 'Write a comment')]",
                "//button[contains(@aria-label, 'Comment')]",
                "//button[contains(@aria-label, 'Reply')]",

                # TIER 5: Generic button patterns (avoid links)
                "//button[contains(@class, 'comment') and not(contains(@href, '/comments/'))]",
                "//button[contains(@data-testid, 'comment') and not(contains(@href, '/comments/'))]",
                "//button[contains(@data-click-id, 'comment') and not(contains(@href, '/comments/'))]",
                "//button[contains(@data-action, 'comment') and not(contains(@href, '/comments/'))]",

                # TIER 6: Form-related comment buttons
                "//form[contains(@class, 'comment')]//button[not(contains(@class, 'cancel'))]",
                "//div[contains(@class, 'comment-form')]//button",
                "//div[contains(@class, 'reply-form')]//button",
                "//div[contains(@class, 'comment-input')]//button",

                # TIER 7: Broader patterns (still avoid navigation links)
                "//button[contains(text(), 'comment') and not(contains(@href, '/comments/'))]",
                "//button[contains(@*, 'comment') and not(contains(@href, '/comments/'))]",
                "//*[@data-post-click-location='comments-button' and not(self::a)]",
                "//*[@name='comments-action-button' and not(self::a)]",

                # TIER 8: LAST RESORT - Navigation links (cause redirects)
                "//a[contains(@href, '/comments/')]",
                "//a[contains(text(), 'comment')]",
                "//a[contains(@aria-label, 'comment')]"
            ]

            for i, selector in enumerate(direct_comment_selectors, 1):
                try:
                    from selenium.webdriver.support.ui import WebDriverWait
                    from selenium.webdriver.support import expected_conditions as EC
                    from selenium.webdriver.common.by import By
                    from selenium.common.exceptions import TimeoutException

                    # Short wait to avoid long delays
                    button = WebDriverWait(self.current_driver, 1).until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )

                    # Log which tier/selector worked
                    tier = "TIER 1-2" if i <= 10 else "TIER 3-4" if i <= 20 else "TIER 5-6" if i <= 30 else "TIER 7 (FALLBACK)"
                    self.logger.info(f"Post: {post_title} - Found comment button with {tier}: {selector[:50]}...")

                    # For navigation links, log warning but still use them
                    try:
                        if button.tag_name.lower() == 'a':
                            href = button.get_attribute('href') or ''
                            if '/comments/' in href:
                                self.logger.warning(f"Post: {post_title} - Using navigation link (may cause redirect): {selector[:50]}...")
                            else:
                                self.logger.info(f"Post: {post_title} - Using link element: {selector[:50]}...")
                        else:
                            self.logger.info(f"Post: {post_title} - Using button element: {selector[:50]}...")
                    except Exception as attr_error:
                        self.logger.debug(f"Post: {post_title} - Could not check element attributes: {str(attr_error)}")

                    # Return the element regardless of attribute check
                    self.logger.info(f"Post: {post_title} - RETURNING ELEMENT for click")
                    return button

                except TimeoutException:
                    continue
                except Exception as e:
                    self.logger.debug(f"Post: {post_title} - Error with selector {i}: {str(e)}")
                    continue

            self.logger.warning(f"Post: {post_title} - No direct comment action button found")
            return None

        except Exception as e:
            post_title = self.current_post.get('title', 'Unknown')[:30] if self.current_post else 'Unknown'
            self.logger.error(f"Post: {post_title} - Error finding direct comment button: {str(e)}")
            return None

    def _log_page_diagnostic_info(self):
        """
        Log diagnostic information about current page state
        """
        try:
            post_title = self.current_post.get('title', 'Unknown')[:30] if self.current_post else 'Unknown'

            self.logger.info(f"Post: {post_title} - PAGE DIAGNOSTIC INFORMATION:")
            self.logger.info(f"Post: {post_title} - Current URL: {self.current_driver.current_url}")

            # Check for any visible buttons
            try:
                all_buttons = self.current_driver.find_elements(By.TAG_NAME, "button")
                visible_buttons = [btn for btn in all_buttons if btn.is_displayed()]
                self.logger.info(f"Post: {post_title} - Total visible buttons on page: {len(visible_buttons)}")

                # Log first few button texts for debugging
                for i, btn in enumerate(visible_buttons[:5]):
                    try:
                        btn_text = btn.text.strip()[:30] if btn.text else "No text"
                        btn_aria = btn.get_attribute('aria-label')[:30] if btn.get_attribute('aria-label') else "No aria-label"
                        self.logger.info(f"Post: {post_title} - Button {i+1}: '{btn_text}' | aria: '{btn_aria}'")
                    except:
                        continue

            except:
                self.logger.info(f"Post: {post_title} - Could not analyze buttons")

            # Check for comment-related elements
            try:
                comment_elements = self.current_driver.find_elements(By.XPATH, "//*[contains(@class, 'comment') or contains(text(), 'comment') or contains(@aria-label, 'comment')]")
                self.logger.info(f"Post: {post_title} - Comment-related elements found: {len(comment_elements)}")
            except:
                self.logger.info(f"Post: {post_title} - Could not find comment elements")

            # Check page title
            try:
                page_title = self.current_driver.title
                self.logger.info(f"Post: {post_title} - Page title: {page_title[:100]}...")
            except:
                self.logger.info(f"Post: {post_title} - Could not get page title")

        except Exception as e:
            self.logger.error(f"Error in page diagnostic logging: {str(e)}")

    def _verify_comments_section_expanded(self) -> bool:
        """
        Verify that comments section has expanded after first click

        Returns:
            bool: True if comments section appears expanded, False otherwise
        """
        try:
            post_title = self.current_post.get('title', 'Unknown')[:30] if self.current_post else 'Unknown'

            # Look for indicators that comments section is expanded
            expansion_indicators = [
                # Comments container selectors
                "//div[contains(@class, 'comments')]",
                "//div[contains(@class, 'comment-tree')]",
                "//div[contains(@class, 'commentarea')]",
                "//section[contains(@class, 'comments')]",

                # Individual comment selectors
                "//div[contains(@class, 'comment')]",
                "//article[contains(@class, 'comment')]",
                "//*[contains(@data-testid, 'comment')]",

                # Comment thread selectors
                "//div[contains(@class, 'thread')]",
                "//div[contains(@class, 'comment-thread')]",

                # Generic comment indicators
                "//*[contains(text(), 'ago') and contains(text(), 'points')]",
                "//*[contains(@class, 'score')]",
                "//*[contains(@class, 'author')]"
            ]

            for selector in expansion_indicators:
                try:
                    elements = self.current_driver.find_elements(By.XPATH, selector)
                    if len(elements) > 0:
                        self.logger.info(f"Post: {post_title} - Comments expansion confirmed: {len(elements)} elements found")
                        return True
                except:
                    continue

            self.logger.warning(f"Post: {post_title} - Comments expansion unclear - no clear indicators found")
            return False

        except Exception as e:
            post_title = self.current_post.get('title', 'Unknown')[:30] if self.current_post else 'Unknown'
            self.logger.error(f"Post: {post_title} - Error verifying comments expansion: {str(e)}")
            return False

    def _find_comment_action_button_in_expanded_comments(self):
        """
        Find comment action button specifically in expanded comments view

        Returns:
            WebElement: Comment action button element, None if not found
        """
        try:
            post_title = self.current_post.get('title', 'Unknown')[:30] if self.current_post else 'Unknown'

            # Enhanced selectors for comment action buttons in expanded view
            action_button_selectors = [
                # Primary Reddit comment action buttons
                "//button[@data-post-click-location='comments-button']",
                "//button[@name='comments-action-button']",
                "//button[contains(@data-post-click-location, 'comment')]",

                # Comment form related buttons
                "//button[contains(@aria-label, 'Add a comment')]",
                "//button[contains(@aria-label, 'Reply')]",
                "//button[contains(@aria-label, 'Comment')]",

                # Text-based comment buttons
                "//button[contains(text(), 'Add Comment')]",
                "//button[contains(text(), 'Reply')]",
                "//button[contains(text(), 'Comment')]",
                "//span[text()='Add Comment']//parent::button",
                "//span[text()='Reply']//parent::button",

                # Form-based selectors
                "//form[contains(@class, 'comment')]//button",
                "//div[contains(@class, 'comment-form')]//button",
                "//div[contains(@class, 'reply-form')]//button",

                # Generic action buttons near comment area
                "//div[contains(@class, 'comment')]//button[not(contains(@class, 'vote'))]",
                "//section[contains(@class, 'comment')]//button",

                # Data attribute based
                "//button[contains(@data-testid, 'comment')]",
                "//button[contains(@data-action, 'comment')]",
                "//button[contains(@data-click-id, 'comment')]"
            ]

            for selector in action_button_selectors:
                try:
                    from selenium.webdriver.support.ui import WebDriverWait
                    from selenium.webdriver.support import expected_conditions as EC
                    from selenium.webdriver.common.by import By
                    from selenium.common.exceptions import TimeoutException

                    action_button = WebDriverWait(self.current_driver, 1).until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )
                    self.logger.info(f"Post: {post_title} - Found action button with selector: {selector[:50]}...")
                    return action_button
                except TimeoutException:
                    continue

            self.logger.warning(f"Post: {post_title} - No comment action button found in expanded view")
            return None

        except Exception as e:
            post_title = self.current_post.get('title', 'Unknown')[:30] if self.current_post else 'Unknown'
            self.logger.error(f"Post: {post_title} - Error finding action button in expanded comments: {str(e)}")
            return None

    def _log_enhanced_diagnostic_information(self):
        """
        Log enhanced diagnostic information for troubleshooting
        """
        try:
            post_title = self.current_post.get('title', 'Unknown')[:30] if self.current_post else 'Unknown'

            self.logger.info(f"Post: {post_title} - ENHANCED DIAGNOSTIC INFORMATION:")
            self.logger.info(f"Post: {post_title} - Current URL: {self.current_driver.current_url}")

            # Check for any visible buttons
            try:
                all_buttons = self.current_driver.find_elements(By.TAG_NAME, "button")
                visible_buttons = [btn for btn in all_buttons if btn.is_displayed()]
                self.logger.info(f"Post: {post_title} - Total visible buttons on page: {len(visible_buttons)}")
            except:
                self.logger.info(f"Post: {post_title} - Could not count buttons")

            # Check for any comment-related elements
            try:
                comment_elements = self.current_driver.find_elements(By.XPATH, "//*[contains(@class, 'comment') or contains(text(), 'comment')]")
                self.logger.info(f"Post: {post_title} - Comment-related elements found: {len(comment_elements)}")
            except:
                self.logger.info(f"Post: {post_title} - Could not find comment elements")

            # Check page title
            try:
                page_title = self.current_driver.title
                self.logger.info(f"Post: {post_title} - Page title: {page_title[:100]}...")
            except:
                self.logger.info(f"Post: {post_title} - Could not get page title")

        except Exception as e:
            self.logger.error(f"Error in enhanced diagnostic logging: {str(e)}")

    def log_activity_results(self) -> None:
        """Log comprehensive activity results"""
        try:
            self.logger.info("=" * 60)
            self.logger.info("COMMENTING ACTIVITIES SUMMARY")
            self.logger.info("=" * 60)
            
            # Overall statistics
            self.logger.info(f"Total Sessions: {len(self.session_results)}")
            self.logger.info(f"Total Comments Attempted: {self.total_comments_attempted}")
            self.logger.info(f"Total Comments Successful: {self.total_comments_successful}")
            self.logger.info(f"Total Comments Failed: {self.total_comments_failed}")
            
            if self.total_comments_attempted > 0:
                overall_success_rate = (self.total_comments_successful / self.total_comments_attempted) * 100
                self.logger.info(f"Overall Success Rate: {overall_success_rate:.1f}%")
            
            # Session details
            for i, session in enumerate(self.session_results, 1):
                self.logger.info(f"\nSession {i} - Account: {session['account']}")
                self.logger.info(f"  Status: {session['status']}")
                self.logger.info(f"  Duration: {session.get('duration', 0):.1f} seconds")
                self.logger.info(f"  Posts Found: {session['posts_found']}")
                self.logger.info(f"  Comments Attempted: {session['comments_attempted']}")
                self.logger.info(f"  Comments Successful: {session['comments_successful']}")
                self.logger.info(f"  Comments Failed: {session['comments_failed']}")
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
            self.current_comment_manager = None
            self.current_account = None
    
    def get_session_summary(self) -> Dict:
        """Get summary of all sessions"""
        return {
            'total_sessions': len(self.session_results),
            'total_comments_attempted': self.total_comments_attempted,
            'total_comments_successful': self.total_comments_successful,
            'total_comments_failed': self.total_comments_failed,
            'overall_success_rate': (self.total_comments_successful / self.total_comments_attempted * 100) if self.total_comments_attempted > 0 else 0,
            'sessions': self.session_results
        }
    
    def set_timing_configuration(self, min_delay: int = 120, max_delay: int = 300, posts_per_subreddit: int = 3):
        """
        Configure timing settings for commenting

        Args:
            min_delay (int): Minimum delay between comments in seconds
            max_delay (int): Maximum delay between comments in seconds
            posts_per_subreddit (int): Number of posts to comment on per subreddit
        """
        self.min_comment_delay = min_delay
        self.max_comment_delay = max_delay
        self.posts_per_subreddit = posts_per_subreddit

        self.logger.info(f"Timing configuration updated:")
        self.logger.info(f"  Comment delay: {min_delay}-{max_delay} seconds")
        self.logger.info(f"  Posts per subreddit: {posts_per_subreddit}")

    def create_comment(self, post_url: str, comment_text: str) -> Dict:
        """
        Create a Reddit comment via browser automation

        Args:
            post_url (str): URL of the Reddit post to comment on (full Reddit URL)
            comment_text (str): Comment content/text body

        Returns:
            dict: {
                'success': bool,
                'comment_id': str or None,
                'error': str or None,
                'timestamp': str,
                'post_url': str
            }
        """
        try:
            self.logger.info(f"Creating comment on post: {post_url[:100]}...")

            # Initialize result structure
            result = {
                'success': False,
                'comment_id': None,
                'error': None,
                'timestamp': datetime.now().isoformat(),
                'post_url': post_url
            }

            # Validate inputs
            if not post_url or not post_url.strip():
                result['error'] = 'Post URL cannot be empty'
                return result

            if not comment_text or not comment_text.strip():
                result['error'] = 'Comment text cannot be empty'
                return result

            if len(comment_text) > 10000:  # Reddit comment limit
                result['error'] = f'Comment text too long: {len(comment_text)} characters (max 10000)'
                return result

            # Verify browser is available
            if not self.current_driver:
                result['error'] = 'No browser session available. Initialize session first.'
                return result

            # Step 1: Navigate to post URL
            if not self._navigate_to_post(post_url):
                result['error'] = 'Failed to navigate to post URL'
                return result

            # Step 2: Verify we're logged in
            if not self._verify_login_status():
                result['error'] = 'Not logged in to Reddit or login session expired'
                return result

            # Step 3: Find comment input field
            comment_field = self._find_comment_input_field()
            if not comment_field:
                result['error'] = 'Failed to find comment input field'
                return result

            # Step 4: Fill comment text
            if not self._fill_comment_text(comment_field, comment_text):
                result['error'] = 'Failed to fill comment text'
                return result

            # Step 5: Submit comment
            comment_id = self._submit_comment()
            if comment_id:
                result['success'] = True
                result['comment_id'] = comment_id
                self.logger.info(f"Successfully created comment: {comment_id}")
            else:
                result['error'] = 'Failed to submit comment'

            return result

        except Exception as e:
            self.logger.error(f"Critical error in create_comment: {str(e)}")
            return {
                'success': False,
                'comment_id': None,
                'error': f'Critical error: {str(e)}',
                'timestamp': datetime.now().isoformat(),
                'post_url': post_url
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

    def _navigate_to_post(self, post_url: str) -> bool:
        """Navigate to specific Reddit post URL"""
        try:
            self.logger.info(f"Navigating to post: {post_url}")

            # Validate URL format
            if not ('reddit.com' in post_url and '/comments/' in post_url):
                self.logger.error("Invalid Reddit post URL format")
                return False

            # Navigate to post
            self.current_driver.get(post_url)
            self.timing.page_load_wait()

            # Check if page loaded successfully
            try:
                # Wait for post content to load
                WebDriverWait(self.current_driver, 10).until(
                    EC.any_of(
                        EC.presence_of_element_located((By.XPATH, "//h1")),
                        EC.presence_of_element_located((By.XPATH, "//div[contains(@class, 'Post')]")),
                        EC.presence_of_element_located((By.XPATH, "//div[contains(@data-testid, 'post')]"))
                    )
                )
                self.logger.info("Successfully navigated to post")
                return True

            except TimeoutException:
                self.logger.error("Post content did not load within timeout")
                return False

        except Exception as e:
            self.logger.error(f"Error navigating to post: {str(e)}")
            return False

    def _find_comment_input_field(self):
        """Find comment input field with multiple selector strategies"""
        try:
            self.logger.info("Finding comment input field...")

            # Scroll to comment section if needed
            try:
                self.current_driver.execute_script("window.scrollTo(0, document.body.scrollHeight/2);")
                self.timing.action_delay()
            except:
                pass

            # Look for comment input field with multiple selectors
            comment_selectors = [
                (By.CSS_SELECTOR, "textarea[placeholder*='comment']"),
                (By.CSS_SELECTOR, "textarea[placeholder*='Comment']"),
                (By.CSS_SELECTOR, "[data-testid='comment-input']"),
                (By.CSS_SELECTOR, "div[contenteditable='true'][placeholder*='comment']"),
                (By.CSS_SELECTOR, "div[contenteditable='true'][placeholder*='Comment']"),
                (By.XPATH, "//textarea[contains(@placeholder, 'Add a comment')]"),
                (By.XPATH, "//textarea[contains(@placeholder, 'What are your thoughts')]"),
                (By.XPATH, "//div[@contenteditable='true' and contains(@placeholder, 'comment')]"),
                (By.XPATH, "//textarea[contains(@class, 'comment')]"),
                (By.XPATH, "//div[contains(@class, 'comment-input')]//textarea"),
                (By.XPATH, "//div[contains(@class, 'comment-input')]//div[@contenteditable='true']"),
                (By.CSS_SELECTOR, "textarea[name='text']"),
                (By.CSS_SELECTOR, "textarea[name='comment']")
            ]

            comment_field = None
            for selector_type, selector in comment_selectors:
                try:
                    comment_field = WebDriverWait(self.current_driver, 5).until(
                        EC.presence_of_element_located((selector_type, selector))
                    )
                    self.logger.info(f"Found comment field with selector: {selector}")
                    break
                except TimeoutException:
                    continue

            if not comment_field:
                # Try clicking on comment area to reveal input field
                try:
                    comment_area_selectors = [
                        (By.XPATH, "//div[contains(text(), 'Add a comment')]"),
                        (By.XPATH, "//div[contains(text(), 'Comment')]"),
                        (By.XPATH, "//button[contains(text(), 'Add a comment')]"),
                        (By.CSS_SELECTOR, "[data-testid='comment-button']")
                    ]

                    for selector_type, selector in comment_area_selectors:
                        try:
                            comment_area = WebDriverWait(self.current_driver, 3).until(
                                EC.element_to_be_clickable((selector_type, selector))
                            )
                            if not self._safe_click_element(comment_area):
                                continue  # Try next selector
                            self.timing.action_delay()

                            # Try to find input field again after clicking
                            for sel_type, sel in comment_selectors[:5]:  # Try first 5 selectors
                                try:
                                    comment_field = WebDriverWait(self.current_driver, 3).until(
                                        EC.presence_of_element_located((sel_type, sel))
                                    )
                                    self.logger.info(f"Found comment field after clicking: {sel}")
                                    break
                                except TimeoutException:
                                    continue

                            if comment_field:
                                break

                        except TimeoutException:
                            continue

                except Exception as e:
                    self.logger.warning(f"Error trying to click comment area: {str(e)}")

            if comment_field:
                # Scroll to comment field
                try:
                    self.current_driver.execute_script("arguments[0].scrollIntoView(true);", comment_field)
                    self.timing.action_delay()
                except:
                    pass

                return comment_field
            else:
                self.logger.error("Could not find comment input field")
                return None

        except Exception as e:
            self.logger.error(f"Error finding comment input field: {str(e)}")
            return None

    def _fill_comment_text(self, comment_field, comment_text: str) -> bool:
        """Fill comment text with human-like typing"""
        try:
            self.logger.info("Filling comment text...")

            # Click on comment field to focus
            if not self._safe_click_element(comment_field):
                self.logger.warning("Could not click comment field safely")
            self.timing.action_delay()

            # Clear field if needed
            try:
                if comment_field.tag_name.lower() == 'textarea':
                    comment_field.clear()
                else:
                    # For contenteditable divs
                    comment_field.send_keys(Keys.CONTROL + "a")
                    comment_field.send_keys(Keys.DELETE)

                self.timing.action_delay()
            except:
                pass

            # Human-like typing
            self._human_type_text(comment_field, comment_text)

            self.logger.info("Comment text filled successfully")
            return True

        except Exception as e:
            self.logger.error(f"Error filling comment text: {str(e)}")
            return False

    def _submit_comment(self) -> Optional[str]:
        """Submit comment and return comment ID if successful"""
        try:
            self.logger.info("Submitting comment...")

            # Look for submit button with multiple selectors
            submit_selectors = [
                (By.XPATH, "//button[contains(text(), 'Comment')]"),
                (By.XPATH, "//button[contains(text(), 'Reply')]"),
                (By.XPATH, "//button[contains(text(), 'Post')]"),
                (By.CSS_SELECTOR, "button[data-testid='comment-submit']"),
                (By.CSS_SELECTOR, "button[data-testid='reply-button']"),
                (By.XPATH, "//button[@type='submit']"),
                (By.CSS_SELECTOR, "button[aria-label*='Comment']"),
                (By.CSS_SELECTOR, "button[aria-label*='Reply']"),
                (By.XPATH, "//button[contains(@class, 'submit')]"),
                (By.XPATH, "//input[@type='submit']"),
                (By.XPATH, "//button[contains(@class, 'comment')]")
            ]

            submit_button = None
            for selector_type, selector in submit_selectors:
                try:
                    submit_button = WebDriverWait(self.current_driver, 5).until(
                        EC.element_to_be_clickable((selector_type, selector))
                    )
                    self.logger.info(f"Found submit button with selector: {selector}")
                    break
                except TimeoutException:
                    continue

            if not submit_button:
                self.logger.error("Could not find submit button")
                return None

            # Human-like behavior before submission
            self.timing.action_delay()

            # Click submit button
            if not self._safe_click_element(submit_button):
                self.logger.error("Could not click submit button safely")
                return None
            self.logger.info("Submit button clicked")

            # Wait for submission to complete
            self.timing.page_load_wait()

            # Try to extract comment ID
            comment_id = self._extract_comment_id()

            if comment_id:
                self.logger.info(f"Comment submitted successfully: {comment_id}")
                return comment_id
            else:
                # Check for error messages
                error_msg = self._check_for_submission_errors()
                if error_msg:
                    self.logger.error(f"Comment submission failed: {error_msg}")
                else:
                    self.logger.info("Comment may have been submitted but ID not found")
                    return "comment_submitted"  # Return generic success indicator

        except Exception as e:
            self.logger.error(f"Error submitting comment: {str(e)}")
            return None

    def _extract_comment_id(self) -> Optional[str]:
        """Extract comment ID after successful submission"""
        try:
            # Wait a bit for page to update
            time.sleep(3)

            # Look for comment ID in URL or page elements
            current_url = self.current_driver.current_url

            # Check if URL contains comment ID
            if '/comments/' in current_url and '#' in current_url:
                comment_id = current_url.split('#')[-1]
                if comment_id and len(comment_id) > 5:  # Basic validation
                    self.logger.info(f"Comment ID extracted from URL: {comment_id}")
                    return comment_id

            # Try to find comment in page elements
            comment_selectors = [
                (By.XPATH, "//div[contains(@class, 'comment') and contains(@id, 't1_')]"),
                (By.XPATH, "//div[@data-testid='comment']"),
                (By.XPATH, "//div[contains(@class, 'Comment')]"),
                (By.CSS_SELECTOR, "[data-comment-id]")
            ]

            for selector_type, selector in comment_selectors:
                try:
                    comment_elements = self.current_driver.find_elements(selector_type, selector)
                    if comment_elements:
                        # Get the last comment (most recent)
                        last_comment = comment_elements[-1]

                        # Try to extract ID from various attributes
                        for attr in ['id', 'data-comment-id', 'data-fullname']:
                            comment_id = last_comment.get_attribute(attr)
                            if comment_id:
                                self.logger.info(f"Comment ID found: {comment_id}")
                                return comment_id

                        # If no ID found, return generic success
                        return "comment_submitted"

                except Exception:
                    continue

            self.logger.warning("Could not extract comment ID")
            return "comment_submitted"  # Return generic success indicator

        except Exception as e:
            self.logger.error(f"Error extracting comment ID: {str(e)}")
            return None

    def _check_for_submission_errors(self) -> Optional[str]:
        """Check for error messages after comment submission attempt"""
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
                (By.XPATH, "//div[contains(text(), 'restricted')]"),
                (By.XPATH, "//div[contains(text(), 'archived')]"),
                (By.XPATH, "//div[contains(text(), 'locked')]")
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

    def _human_type_text(self, element, text: str):
        """Type text with human-like behavior"""
        try:
            for char in text:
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
            # Fallback to regular typing
            element.send_keys(text)

    def find_posts_to_comment(self, subreddit: str, limit: int = 5) -> List[Dict]:
        """
        Find suitable Reddit posts for commenting

        Args:
            subreddit (str): Target subreddit name (without r/ prefix)
            limit (int): Maximum number of posts to find (default: 5)

        Returns:
            list: [
                {
                    'title': str,
                    'url': str,
                    'content_preview': str,
                    'upvotes': int,
                    'comments_count': int,
                    'suitable': bool,
                    'post_id': str,
                    'age': str,
                    'is_archived': bool,
                    'is_locked': bool,
                    'already_commented': bool
                }
            ]
        """
        try:
            self.logger.info(f"Finding posts to comment on in r/{subreddit} (limit: {limit})")

            # Validate inputs
            if not subreddit or not subreddit.strip():
                self.logger.error("Subreddit name cannot be empty")
                return []

            if limit <= 0:
                self.logger.error("Limit must be greater than 0")
                return []

            # Verify browser is available
            if not self.current_driver:
                self.logger.error("No browser session available. Initialize session first.")
                return []

            # Step 1: Navigate to subreddit
            if not self._navigate_to_subreddit(subreddit):
                self.logger.error(f"Failed to navigate to r/{subreddit}")
                return []

            # Step 2: Validate subreddit access
            if not self._validate_subreddit_access():
                self.logger.error(f"Cannot access r/{subreddit} - may be private or banned")
                return []

            # Step 3: Find post containers
            post_containers = self._find_post_containers()
            if not post_containers:
                self.logger.warning(f"No posts found in r/{subreddit}")
                return []

            # Step 4: Extract and filter posts
            suitable_posts = []
            posts_processed = 0

            for container in post_containers:
                if len(suitable_posts) >= limit:
                    break

                try:
                    # Extract post data
                    post_data = self._extract_post_data(container)
                    if not post_data:
                        continue

                    posts_processed += 1

                    # Check suitability
                    suitability = self._check_post_suitability(post_data, container)
                    post_data.update(suitability)

                    # Add to results (both suitable and unsuitable for debugging)
                    suitable_posts.append(post_data)

                    # Human-like delay between processing posts
                    delay = random.uniform(0.5, 2.0)
                    time.sleep(delay)

                except Exception as e:
                    self.logger.warning(f"Error processing post: {str(e)}")
                    continue

            # Filter for only suitable posts
            truly_suitable = [post for post in suitable_posts if post.get('suitable', False)]

            self.logger.info(f"Found {len(suitable_posts)} posts, {len(truly_suitable)} suitable for commenting")

            return suitable_posts[:limit]  # Return all for debugging, caller can filter

        except Exception as e:
            self.logger.error(f"Critical error in find_posts_to_comment: {str(e)}")
            return []

    def _navigate_to_subreddit(self, subreddit: str) -> bool:
        """Navigate to target subreddit with error handling"""
        try:
            self.logger.info(f"Navigating to r/{subreddit}")

            # Construct subreddit URL
            subreddit_url = f"https://www.reddit.com/r/{subreddit}/"

            # Navigate to subreddit
            self.current_driver.get(subreddit_url)
            self.timing.page_load_wait()

            # Add human-like delay
            delay = random.uniform(2.0, 5.0)
            time.sleep(delay)

            # Check if page loaded successfully
            try:
                # Wait for subreddit content to load
                WebDriverWait(self.current_driver, 10).until(
                    EC.any_of(
                        EC.presence_of_element_located((By.XPATH, "//h1")),
                        EC.presence_of_element_located((By.XPATH, "//div[contains(@data-testid, 'post')]")),
                        EC.presence_of_element_located((By.XPATH, "//article")),
                        EC.presence_of_element_located((By.XPATH, "//div[contains(@class, 'Post')]"))
                    )
                )
                self.logger.info(f"Successfully navigated to r/{subreddit}")
                return True

            except TimeoutException:
                self.logger.error(f"Subreddit content did not load within timeout for r/{subreddit}")
                return False

        except Exception as e:
            self.logger.error(f"Error navigating to subreddit r/{subreddit}: {str(e)}")
            return False

    def _validate_subreddit_access(self) -> bool:
        """Verify subreddit is accessible (not private, banned, etc.)"""
        try:
            # Check for error indicators
            error_indicators = [
                (By.XPATH, "//h3[contains(text(), 'private')]"),
                (By.XPATH, "//h3[contains(text(), 'banned')]"),
                (By.XPATH, "//h3[contains(text(), 'quarantined')]"),
                (By.XPATH, "//div[contains(text(), 'private')]"),
                (By.XPATH, "//div[contains(text(), 'banned')]"),
                (By.XPATH, "//div[contains(text(), 'Sorry')]"),
                (By.XPATH, "//div[contains(text(), 'not found')]"),
                (By.CSS_SELECTOR, "[data-testid='private-community']"),
                (By.CSS_SELECTOR, "[data-testid='banned-community']")
            ]

            for selector_type, selector in error_indicators:
                try:
                    WebDriverWait(self.current_driver, 2).until(
                        EC.presence_of_element_located((selector_type, selector))
                    )
                    self.logger.warning("Subreddit access restricted (private/banned/quarantined)")
                    return False
                except TimeoutException:
                    continue

            # Check for posts or content indicators
            content_indicators = [
                (By.XPATH, "//div[contains(@data-testid, 'post')]"),
                (By.XPATH, "//article"),
                (By.XPATH, "//div[contains(@class, 'Post')]"),
                (By.XPATH, "//div[contains(@class, 'thing')]"),
                (By.XPATH, "//div[contains(text(), 'No posts')]")  # Empty but accessible
            ]

            for selector_type, selector in content_indicators:
                try:
                    WebDriverWait(self.current_driver, 3).until(
                        EC.presence_of_element_located((selector_type, selector))
                    )
                    self.logger.info("Subreddit access validated - content found")
                    return True
                except TimeoutException:
                    continue

            self.logger.warning("Could not validate subreddit access - no clear indicators")
            return True  # Assume accessible if no clear error indicators

        except Exception as e:
            self.logger.error(f"Error validating subreddit access: {str(e)}")
            return False

    def _find_post_containers(self) -> List:
        """Find post container elements with multiple selector strategies"""
        try:
            self.logger.info("Finding post containers...")

            # Scroll to ensure posts are loaded
            self._scroll_to_load_posts()

            # Multiple selectors for post containers
            post_selectors = [
                (By.CSS_SELECTOR, "[data-testid='post-container']"),
                (By.CSS_SELECTOR, "div[data-testid*='post']"),
                (By.XPATH, "//article"),
                (By.XPATH, "//div[contains(@class, 'Post')]"),
                (By.XPATH, "//div[contains(@class, 'thing')]"),
                (By.CSS_SELECTOR, "div[data-click-id='body']"),
                (By.XPATH, "//div[contains(@id, 't3_')]"),
                (By.CSS_SELECTOR, "div[data-fullname*='t3_']"),
                (By.XPATH, "//div[contains(@class, 'entry')]"),
                (By.CSS_SELECTOR, "div[data-type='link']")
            ]

            post_containers = []

            for selector_type, selector in post_selectors:
                try:
                    containers = self.current_driver.find_elements(selector_type, selector)
                    if containers:
                        self.logger.info(f"Found {len(containers)} post containers with selector: {selector}")
                        post_containers = containers
                        break
                except Exception as e:
                    self.logger.debug(f"Selector {selector} failed: {str(e)}")
                    continue

            if not post_containers:
                self.logger.warning("No post containers found with any selector")
                return []

            # Filter out duplicate or invalid containers
            valid_containers = []
            seen_posts = set()

            for container in post_containers:
                try:
                    # Try to get a unique identifier for the post
                    post_id = None
                    for attr in ['data-fullname', 'data-id', 'id']:
                        post_id = container.get_attribute(attr)
                        if post_id:
                            break

                    # If no ID found, use position as identifier
                    if not post_id:
                        post_id = f"pos_{len(valid_containers)}"

                    if post_id not in seen_posts:
                        seen_posts.add(post_id)
                        valid_containers.append(container)

                except Exception:
                    # If we can't get ID, still include it
                    valid_containers.append(container)

            self.logger.info(f"Found {len(valid_containers)} valid post containers")
            return valid_containers[:20]  # Limit to first 20 posts for performance

        except Exception as e:
            self.logger.error(f"Error finding post containers: {str(e)}")
            return []

    def _scroll_to_load_posts(self):
        """Scroll page to load posts with human-like behavior"""
        try:
            self.logger.info("Scrolling to load posts...")

            # Initial scroll to middle of page
            self.current_driver.execute_script("window.scrollTo(0, document.body.scrollHeight/3);")
            time.sleep(random.uniform(1.0, 2.0))

            # Scroll down a bit more
            self.current_driver.execute_script("window.scrollTo(0, document.body.scrollHeight/2);")
            time.sleep(random.uniform(1.0, 2.0))

            # Scroll back up slightly (human-like behavior)
            self.current_driver.execute_script("window.scrollTo(0, document.body.scrollHeight/3);")
            time.sleep(random.uniform(0.5, 1.5))

        except Exception as e:
            self.logger.warning(f"Error scrolling page: {str(e)}")

    def _extract_post_data(self, container) -> Optional[Dict]:
        """Extract post data from post container element"""
        try:
            post_data = {
                'title': '',
                'url': '',
                'content_preview': '',
                'upvotes': 0,
                'comments_count': 0,
                'post_id': '',
                'age': '',
                'is_archived': False,
                'is_locked': False,
                'already_commented': False,
                'suitable': False
            }

            # Extract title
            title_selectors = [
                (By.CSS_SELECTOR, "h3"),
                (By.CSS_SELECTOR, "[data-testid='post-title']"),
                (By.CSS_SELECTOR, "a[data-click-id='body']"),
                (By.XPATH, ".//h3//a"),
                (By.XPATH, ".//a[contains(@class, 'title')]"),
                (By.XPATH, ".//div[contains(@class, 'title')]//a"),
                (By.CSS_SELECTOR, ".title a"),
                (By.XPATH, ".//p[contains(@class, 'title')]")
            ]

            for selector_type, selector in title_selectors:
                try:
                    title_element = container.find_element(selector_type, selector)
                    post_data['title'] = title_element.text.strip()
                    if post_data['title']:
                        break
                except:
                    continue

            # Extract URL
            url_selectors = [
                (By.CSS_SELECTOR, "a[data-click-id='body']"),
                (By.XPATH, ".//h3//a"),
                (By.XPATH, ".//a[contains(@class, 'title')]"),
                (By.CSS_SELECTOR, ".title a"),
                (By.XPATH, ".//a[contains(@href, '/comments/')]")
            ]

            for selector_type, selector in url_selectors:
                try:
                    url_element = container.find_element(selector_type, selector)
                    href = url_element.get_attribute('href')
                    if href and '/comments/' in href:
                        post_data['url'] = href
                        break
                except:
                    continue

            # Extract post ID from URL or attributes
            if post_data['url']:
                try:
                    # Extract from URL: /r/subreddit/comments/POST_ID/title
                    url_parts = post_data['url'].split('/')
                    if 'comments' in url_parts:
                        comments_index = url_parts.index('comments')
                        if comments_index + 1 < len(url_parts):
                            post_data['post_id'] = url_parts[comments_index + 1]
                except:
                    pass

            # Try to get post ID from attributes if not found in URL
            if not post_data['post_id']:
                for attr in ['data-fullname', 'data-id', 'id']:
                    try:
                        attr_value = container.get_attribute(attr)
                        if attr_value:
                            post_data['post_id'] = attr_value
                            break
                    except:
                        continue

            # Extract upvotes
            upvote_selectors = [
                (By.CSS_SELECTOR, "[data-testid='upvote-button'] + span"),
                (By.CSS_SELECTOR, "[aria-label*='upvote']"),
                (By.XPATH, ".//div[contains(@class, 'score')]"),
                (By.XPATH, ".//span[contains(@class, 'score')]"),
                (By.CSS_SELECTOR, ".score"),
                (By.XPATH, ".//div[contains(text(), 'point')]"),
                (By.XPATH, ".//span[contains(text(), 'point')]")
            ]

            for selector_type, selector in upvote_selectors:
                try:
                    upvote_element = container.find_element(selector_type, selector)
                    upvote_text = upvote_element.text.strip()
                    # Extract number from text like "123 points" or "1.2k"
                    import re
                    numbers = re.findall(r'[\d.]+', upvote_text)
                    if numbers:
                        upvote_str = numbers[0]
                        if 'k' in upvote_text.lower():
                            post_data['upvotes'] = int(float(upvote_str) * 1000)
                        else:
                            post_data['upvotes'] = int(float(upvote_str))
                        break
                except:
                    continue

            # Extract comment count
            comment_selectors = [
                (By.CSS_SELECTOR, "[data-testid='comment-count']"),
                (By.XPATH, ".//a[contains(text(), 'comment')]"),
                (By.XPATH, ".//span[contains(text(), 'comment')]"),
                (By.CSS_SELECTOR, ".comments"),
                (By.XPATH, ".//div[contains(@class, 'comments')]"),
                (By.XPATH, ".//a[contains(@href, '/comments/')]")
            ]

            for selector_type, selector in comment_selectors:
                try:
                    comment_element = container.find_element(selector_type, selector)
                    comment_text = comment_element.text.strip()
                    # Extract number from text like "123 comments"
                    import re
                    numbers = re.findall(r'\d+', comment_text)
                    if numbers:
                        post_data['comments_count'] = int(numbers[0])
                        break
                except:
                    continue

            # Extract content preview (if available)
            content_selectors = [
                (By.CSS_SELECTOR, "[data-testid='post-content']"),
                (By.XPATH, ".//div[contains(@class, 'expando')]"),
                (By.XPATH, ".//div[contains(@class, 'usertext-body')]"),
                (By.CSS_SELECTOR, ".usertext-body"),
                (By.XPATH, ".//p")
            ]

            for selector_type, selector in content_selectors:
                try:
                    content_element = container.find_element(selector_type, selector)
                    content_text = content_element.text.strip()
                    if content_text and len(content_text) > 10:
                        post_data['content_preview'] = content_text[:200] + "..." if len(content_text) > 200 else content_text
                        break
                except:
                    continue

            # Extract age/time
            age_selectors = [
                (By.CSS_SELECTOR, "[data-testid='post-timestamp']"),
                (By.XPATH, ".//time"),
                (By.XPATH, ".//span[contains(@class, 'age')]"),
                (By.XPATH, ".//div[contains(text(), 'ago')]"),
                (By.XPATH, ".//span[contains(text(), 'ago')]")
            ]

            for selector_type, selector in age_selectors:
                try:
                    age_element = container.find_element(selector_type, selector)
                    post_data['age'] = age_element.text.strip()
                    if post_data['age']:
                        break
                except:
                    continue

            # Basic validation
            if not post_data['title'] or not post_data['url']:
                self.logger.debug("Post missing title or URL, skipping")
                return None

            return post_data

        except Exception as e:
            self.logger.warning(f"Error extracting post data: {str(e)}")
            return None

    def _check_post_suitability(self, post_data: Dict, container) -> Dict:
        """Check if post is suitable for commenting"""
        try:
            suitability = {
                'is_archived': False,
                'is_locked': False,
                'already_commented': False,
                'suitable': False
            }

            # Check for archived status
            archived_indicators = [
                (By.XPATH, ".//span[contains(text(), 'archived')]"),
                (By.XPATH, ".//div[contains(text(), 'archived')]"),
                (By.CSS_SELECTOR, "[data-testid='archived-post']"),
                (By.XPATH, ".//i[contains(@class, 'archive')]"),
                (By.XPATH, ".//span[contains(@class, 'archived')]")
            ]

            for selector_type, selector in archived_indicators:
                try:
                    container.find_element(selector_type, selector)
                    suitability['is_archived'] = True
                    self.logger.debug(f"Post {post_data.get('post_id', 'unknown')} is archived")
                    break
                except:
                    continue

            # Check for locked status
            locked_indicators = [
                (By.XPATH, ".//span[contains(text(), 'locked')]"),
                (By.XPATH, ".//div[contains(text(), 'locked')]"),
                (By.CSS_SELECTOR, "[data-testid='locked-post']"),
                (By.XPATH, ".//i[contains(@class, 'lock')]"),
                (By.XPATH, ".//span[contains(@class, 'locked')]")
            ]

            for selector_type, selector in locked_indicators:
                try:
                    container.find_element(selector_type, selector)
                    suitability['is_locked'] = True
                    self.logger.debug(f"Post {post_data.get('post_id', 'unknown')} is locked")
                    break
                except:
                    continue

            # Check if already commented (basic check)
            suitability['already_commented'] = self._check_already_commented(post_data)

            # Determine overall suitability
            suitability['suitable'] = self._evaluate_overall_suitability(post_data, suitability)

            return suitability

        except Exception as e:
            self.logger.warning(f"Error checking post suitability: {str(e)}")
            return {
                'is_archived': False,
                'is_locked': False,
                'already_commented': False,
                'suitable': False
            }

    def _check_already_commented(self, post_data: Dict) -> bool:
        """Check if current user already commented on this post"""
        try:
            # This is a basic implementation - in a full implementation,
            # we would need to navigate to the post and check comments
            # For now, we'll assume not commented to avoid complexity
            return False

        except Exception as e:
            self.logger.warning(f"Error checking if already commented: {str(e)}")
            return False

    def _evaluate_overall_suitability(self, post_data: Dict, suitability: Dict) -> bool:
        """Evaluate overall suitability based on all criteria"""
        try:
            # Basic suitability criteria
            if suitability['is_archived']:
                self.logger.debug(f"Post {post_data.get('post_id', 'unknown')} unsuitable: archived")
                return False

            if suitability['is_locked']:
                self.logger.debug(f"Post {post_data.get('post_id', 'unknown')} unsuitable: locked")
                return False

            if suitability['already_commented']:
                self.logger.debug(f"Post {post_data.get('post_id', 'unknown')} unsuitable: already commented")
                return False

            # Check minimum engagement thresholds
            min_upvotes = 5  # Minimum upvotes for engagement
            min_comments = 1  # Minimum existing comments

            if post_data.get('upvotes', 0) < min_upvotes:
                self.logger.debug(f"Post {post_data.get('post_id', 'unknown')} unsuitable: low upvotes ({post_data.get('upvotes', 0)})")
                return False

            # Don't require minimum comments - some good posts might have 0 comments
            # if post_data.get('comments_count', 0) < min_comments:
            #     return False

            # Check post age (avoid very old posts)
            age_text = post_data.get('age', '').lower()
            if any(old_indicator in age_text for old_indicator in ['year', 'month']):
                if 'year' in age_text or ('month' in age_text and any(num in age_text for num in ['6', '7', '8', '9', '10', '11', '12'])):
                    self.logger.debug(f"Post {post_data.get('post_id', 'unknown')} unsuitable: too old ({age_text})")
                    return False

            # Check title length (avoid very short titles)
            title_length = len(post_data.get('title', ''))
            if title_length < 10:
                self.logger.debug(f"Post {post_data.get('post_id', 'unknown')} unsuitable: title too short ({title_length} chars)")
                return False

            self.logger.debug(f"Post {post_data.get('post_id', 'unknown')} is suitable for commenting")
            return True

        except Exception as e:
            self.logger.warning(f"Error evaluating suitability: {str(e)}")
            return False
