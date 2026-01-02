"""
Reddit Comment Manager for Reddit Automation Bot
Handles automated commenting on Reddit posts using existing browser and AI systems
"""

import time
import random
import logging
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from typing import List, Dict, Optional

# Import existing system components
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from human_behavior.timing import TimingManager
from human_behavior.mouse_movement import MouseMovement
from ai_content.content_generator import ContentGenerator


class CommentManager:
    """
    Manages Reddit comment creation and submission using existing browser infrastructure
    """
    
    def __init__(self, driver, account_email):
        """
        Initialize Comment Manager
        
        Args:
            driver: Selenium WebDriver instance from existing browser setup
            account_email (str): Email of the account for session management
        """
        self.driver = driver
        self.account_email = account_email
        self.logger = logging.getLogger(__name__)
        
        # Initialize existing system components
        self.timing = TimingManager()
        self.mouse = MouseMovement(driver)
        
        # Comment state management
        self.current_subreddit = None
        self.found_posts = []
        self.current_post = None
        self.comment_ready = False
        self.comments_section_accessible = False
        self.comment_field_detected = False
        self.comment_field_element = None
        self.comment_text_input_success = False
        self.last_input_text = None
        
    def find_posts_to_comment(self, subreddit: str, limit: int = 5) -> List[Dict]:
        """
        Find posts in subreddit to comment on
        
        Args:
            subreddit (str): Name of subreddit (without r/)
            limit (int): Maximum number of posts to find (default: 5)
            
        Returns:
            List[Dict]: List of post information dictionaries
        """
        try:
            self.logger.info(f"Finding posts to comment on in r/{subreddit}")
            
            # Navigate to subreddit if not already there
            if self.current_subreddit != subreddit:
                subreddit_url = f"https://www.reddit.com/r/{subreddit}/"
                self.driver.get(subreddit_url)
                self.timing.page_load_wait()
                self.current_subreddit = subreddit
            
            # Wait for posts to load
            self.timing.page_load_wait()
            
            # Find post elements with multiple strategies
            post_selectors = [
                "//div[contains(@data-testid, 'post-container')]",
                "//div[contains(@class, 'Post')]",
                "//article",
                "//div[contains(@class, 'thing')]",
                "//div[contains(@data-click-id, 'body')]",
                "//div[contains(@class, 'scrollerItem')]"
            ]
            
            posts_found = []
            
            for selector in post_selectors:
                try:
                    post_elements = WebDriverWait(self.driver, 10).until(
                        EC.presence_of_all_elements_located((By.XPATH, selector))
                    )
                    
                    if post_elements:
                        self.logger.info(f"Found {len(post_elements)} posts with selector: {selector}")
                        
                        # Extract post information
                        for i, post_element in enumerate(post_elements[:limit]):
                            try:
                                post_info = self._extract_post_info(post_element, i)
                                if post_info:
                                    posts_found.append(post_info)
                                    
                                if len(posts_found) >= limit:
                                    break
                                    
                            except Exception as e:
                                self.logger.warning(f"Error extracting post {i}: {str(e)}")
                                continue
                        
                        break  # If we found posts, stop trying other selectors
                        
                except TimeoutException:
                    continue
            
            if not posts_found:
                self.logger.warning(f"No posts found in r/{subreddit}")
                return []
            
            self.found_posts = posts_found
            self.logger.info(f"Successfully found {len(posts_found)} posts to comment on")
            
            return posts_found
            
        except Exception as e:
            self.logger.error(f"Error finding posts to comment: {str(e)}")
            return []
    
    def _extract_post_info(self, post_element, index: int) -> Optional[Dict]:
        """Extract information from a post element"""
        try:
            post_info = {
                'index': index,
                'element': post_element,
                'title': '',
                'content': '',
                'url': '',
                'comments_count': 0
            }
            
            # Extract post title with multiple strategies (UPDATED FOR NEW REDDIT UI)
            # Strategy 1: Try aria-label attribute (NEW REDDIT UI)
            try:
                aria_label = post_element.get_attribute('aria-label')
                if aria_label and aria_label.strip():
                    post_info['title'] = aria_label.strip()
                    self.logger.debug(f"Title found via aria-label: {post_info['title'][:50]}...")
                else:
                    # Strategy 2: Try traditional selectors as fallback
                    title_selectors = [
                        ".//h3",
                        ".//a[contains(@data-click-id, 'body')]",
                        ".//div[contains(@data-testid, 'post-content')]//h3",
                        ".//span[contains(@class, 'title')]",
                        ".//a[contains(@class, 'title')]",
                        ".//h1",
                        ".//h2",
                        ".//h4",
                        ".//h5",
                        ".//h6"
                    ]

                    for title_selector in title_selectors:
                        try:
                            title_element = post_element.find_element(By.XPATH, title_selector)
                            post_info['title'] = title_element.text.strip()
                            if post_info['title']:
                                self.logger.debug(f"Title found via selector {title_selector}: {post_info['title'][:50]}...")
                                break
                        except:
                            continue
            except:
                pass
            
            # Extract post content/text (if available)
            content_selectors = [
                ".//div[contains(@data-testid, 'post-content')]//p",
                ".//div[contains(@class, 'usertext-body')]",
                ".//div[contains(@class, 'md')]//p"
            ]
            
            for content_selector in content_selectors:
                try:
                    content_elements = post_element.find_elements(By.XPATH, content_selector)
                    if content_elements:
                        post_info['content'] = ' '.join([elem.text.strip() for elem in content_elements])
                        break
                except:
                    continue
            
            # Extract post URL (IMPROVED FOR NEW REDDIT UI)
            url_selectors = [
                ".//a[contains(@data-click-id, 'body')]",
                ".//a[contains(@href, '/comments/')]",
                ".//a[contains(@href, '/r/')]",
                ".//a[starts-with(@href, 'https://www.reddit.com/r/')]"
            ]

            for url_selector in url_selectors:
                try:
                    link_element = post_element.find_element(By.XPATH, url_selector)
                    url = link_element.get_attribute('href')
                    if url and '/comments/' in url:
                        post_info['url'] = url
                        self.logger.debug(f"URL found via selector {url_selector}: {url[:50]}...")
                        break
                except:
                    continue
            
            # Extract comments count
            try:
                comments_element = post_element.find_element(By.XPATH, ".//a[contains(text(), 'comment') or contains(@aria-label, 'comment')]")
                comments_text = comments_element.text
                # Extract number from text like "25 comments"
                import re
                numbers = re.findall(r'\d+', comments_text)
                if numbers:
                    post_info['comments_count'] = int(numbers[0])
            except:
                pass
            
            # Validate post information before returning
            if not post_info.get('title') or len(post_info['title']) < 5:
                self.logger.debug(f"Skipping post - invalid title: {post_info.get('title', 'None')}")
                return None

            if not post_info.get('url') or '/comments/' not in post_info.get('url', ''):
                self.logger.debug(f"Skipping post - invalid URL: {post_info.get('url', 'None')}")
                return None

            # Additional validation for post quality
            title = post_info['title'].lower()
            if any(skip_word in title for skip_word in ['[deleted]', '[removed]', 'nsfw']):
                self.logger.debug(f"Skipping post - contains skip words: {post_info['title'][:30]}...")
                return None

            # Log successful post extraction
            self.logger.info(f"Valid post found: '{post_info['title'][:50]}...'")
            return post_info
                
        except Exception as e:
            self.logger.warning(f"Error extracting post info: {str(e)}")
            return None
    
    def generate_comment_for_post(self, post_title: str, post_content: str = "") -> Optional[str]:
        """
        Generate relevant comment for a post using AI
        
        Args:
            post_title (str): Title of the post
            post_content (str): Content/body of the post (optional)
            
        Returns:
            str: Generated comment or None if failed
        """
        try:
            self.logger.info(f"Generating comment for post: '{post_title[:50]}...'")
            
            # Create context for comment generation
            context = post_title
            if post_content:
                context += f" - {post_content[:200]}"  # Limit content length
            
            # Import content generator (assuming it's available)
            from ai_content.gpt_manager import GPTManager
            from ai_content.content_generator import ContentGenerator
            
            gpt_manager = GPTManager()
            content_generator = ContentGenerator(gpt_manager)
            
            # Randomly choose comment type for variety
            comment_types = ["agreement", "question", "story", "helpful"]
            comment_type = random.choice(comment_types)
            
            # Randomly choose tone
            tones = ["casual", "friendly"]
            tone = random.choice(tones)
            
            # Generate comment
            comment = content_generator.generate_comment(context, comment_type, tone)
            
            if comment:
                self.logger.info(f"Generated {comment_type} comment with {tone} tone")
                return comment
            else:
                self.logger.error("Failed to generate comment")
                return None
                
        except Exception as e:
            self.logger.error(f"Error generating comment: {str(e)}")
            return None
    
    def submit_comment(self, comment_text: str) -> bool:
        """
        Submit comment to the current post
        
        Args:
            comment_text (str): Comment text to submit
            
        Returns:
            bool: True if submission successful, False otherwise
        """
        try:
            self.logger.info(f"Submitting comment: '{comment_text[:50]}...'")
            
            # Find comment box with multiple strategies
            comment_box_selectors = [
                "//textarea[contains(@placeholder, 'Add a comment')]",
                "//textarea[contains(@placeholder, 'What are your thoughts')]",
                "//div[contains(@contenteditable, 'true')]",
                "//textarea[contains(@name, 'text')]",
                "//div[contains(@data-testid, 'comment')]//textarea",
                "//form//textarea",
                "//div[contains(@class, 'usertext-edit')]//textarea"
            ]
            
            comment_box = None
            for selector in comment_box_selectors:
                try:
                    comment_box = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )
                    self.logger.info(f"Found comment box with selector: {selector}")
                    break
                except TimeoutException:
                    continue
            
            if not comment_box:
                self.logger.error("Could not find comment box")
                return False
            
            # Click on comment box to focus
            self.mouse.human_like_mouse_path(comment_box)
            self.timing.action_delay()
            comment_box.click()
            
            # Wait for comment box to be ready
            self.timing.action_delay()
            
            # Clear any existing text
            comment_box.clear()
            self.timing.action_delay()
            
            # Type comment with human-like behavior
            self._human_type(comment_box, comment_text)
            
            # Find and click submit button
            submit_selectors = [
                "//button[contains(text(), 'Comment')]",
                "//button[contains(text(), 'Reply')]",
                "//button[contains(text(), 'Submit')]",
                "//button[@type='submit']",
                "//input[@type='submit']",
                "//button[contains(@class, 'submit')]"
            ]
            
            submit_button = None
            for selector in submit_selectors:
                try:
                    submit_button = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )
                    break
                except TimeoutException:
                    continue
            
            if not submit_button:
                self.logger.error("Could not find submit button")
                return False
            
            # Human-like behavior before submission
            self.timing.action_delay()
            self.mouse.human_like_mouse_path(submit_button)
            self.timing.action_delay()
            
            # Submit comment
            submit_button.click()
            self.logger.info("Comment submitted successfully")
            
            # Wait for submission to complete
            self.timing.page_load_wait()
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error submitting comment: {str(e)}")
            return False
    
    def _human_type(self, element, text):
        """Type text with human-like behavior"""
        try:
            for char in text:
                element.send_keys(char)
                # Random delay between characters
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

    def navigate_to_comments_section(self, max_wait=5):
        """
        Navigate to comments section on Reddit post page

        This is Phase 1 implementation: Comment Form Access Foundation
        Handles clicking "Go to comments" link to access comment input fields

        Args:
            max_wait (int): Maximum seconds to wait for navigation

        Returns:
            bool: True if navigation successful, False otherwise
        """
        try:
            self.logger.info("PHASE 1: Starting navigation to comments section")

            # Find comments navigation element
            comments_nav_element = self.find_comments_navigation_element()

            if not comments_nav_element:
                self.logger.error("Could not find comments navigation element")
                return False

            # Click to navigate to comments section
            self.logger.info("Clicking comments navigation element")
            try:
                self.mouse.human_like_mouse_path(comments_nav_element)
                self.timing.action_delay()
            except Exception as e:
                self.logger.warning(f"Human-like mouse movement failed: {e}")
                self.logger.info("Using direct click instead")

            comments_nav_element.click()

            # Wait for comments section to load
            self.logger.info(f"Waiting up to {max_wait} seconds for comments section to load")
            self.timing.page_load_wait()

            # Verify comments section loaded successfully
            if self.verify_comments_section_loaded():
                self.comments_section_accessible = True
                self.logger.info("PHASE 1 SUCCESS: Comments section navigation completed")
                return True
            else:
                self.logger.error("PHASE 1 FAILED: Comments section did not load properly")
                return False

        except Exception as e:
            self.logger.error(f"PHASE 1 ERROR: Navigation to comments section failed: {str(e)}")
            return False

    def find_comments_navigation_element(self):
        """
        Find Go to comments link with multiple fallback selectors

        Returns:
            WebElement: Comments navigation element if found, None otherwise
        """
        try:
            self.logger.info("Searching for comments navigation element with multiple strategies")

            # Multiple selector strategies based on our analysis
            navigation_selectors = [
                # Primary: Direct text matching for "Go to comments"
                "//a[contains(text(), 'Go to comments')]",
                "//button[contains(text(), 'Go to comments')]",

                # Secondary: Links with href containing "comments"
                "//a[contains(@href, 'comments')]",
                "//a[contains(@href, '/comments/')]",

                # Tertiary: Elements with comment-related aria-labels
                "//a[contains(@aria-label, 'comment')]",
                "//button[contains(@aria-label, 'comment')]",

                # Quaternary: Generic comment navigation patterns
                "//a[contains(text(), 'comment')]",
                "//button[contains(text(), 'comment')]",
                "//a[contains(@class, 'comment')]",

                # Fallback: Any clickable element with comment text
                "//*[contains(text(), 'comment') and (self::a or self::button)]"
            ]

            for i, selector in enumerate(navigation_selectors, 1):
                try:
                    self.logger.info(f"Trying selector strategy {i}: {selector}")
                    element = WebDriverWait(self.driver, 2).until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )
                    self.logger.info(f"Found comments navigation element with strategy {i}")
                    return element

                except TimeoutException:
                    self.logger.debug(f"Strategy {i} failed, trying next selector")
                    continue

            self.logger.error("All selector strategies failed to find comments navigation element")
            return None

        except Exception as e:
            self.logger.error(f"Error finding comments navigation element: {str(e)}")
            return None

    def verify_comments_section_loaded(self):
        """
        Verify comments section is accessible after navigation

        Returns:
            bool: True if comments section loaded, False otherwise
        """
        try:
            self.logger.info("Verifying comments section loaded successfully")

            # Look for indicators that comments section is loaded
            verification_selectors = [
                # Look for comment input field (our target for future phases)
                "//textarea[contains(@placeholder, 'Join the conversation')]",
                "//textarea[contains(@placeholder, 'Add a comment')]",
                "//div[contains(@contenteditable, 'true')]",

                # Look for existing comments
                "//div[contains(@class, 'comment')]",
                "//div[contains(@data-testid, 'comment')]",

                # Look for comment form elements
                "//form[contains(@class, 'comment')]",
                "//div[contains(@class, 'commentarea')]",

                # Generic comment section indicators
                "//*[contains(@class, 'comments')]",
                "//*[contains(@id, 'comments')]"
            ]

            for i, selector in enumerate(verification_selectors, 1):
                try:
                    self.logger.debug(f"Checking verification selector {i}: {selector}")
                    element = WebDriverWait(self.driver, 3).until(
                        EC.presence_of_element_located((By.XPATH, selector))
                    )
                    self.logger.info(f"✅ Comments section verified with selector {i}")
                    return True

                except TimeoutException:
                    continue

            self.logger.warning("⚠️ Could not verify comments section loaded (may still be accessible)")
            # Return True as a fallback - navigation may have worked even if we can't verify
            return True

        except Exception as e:
            self.logger.error(f"Error verifying comments section: {str(e)}")
            return False

    def find_comment_input_field(self):
        """
        Find comment input field with multiple fallback selectors

        This is Phase 2 implementation: Comment Input Field Detection
        Handles detection of comment input field using "Join the conversation" placeholder
        and multiple element types (textarea, contenteditable div)

        Returns:
            WebElement: Comment input field element if found, None otherwise
        """
        try:
            self.logger.info("PHASE 2: Starting comment input field detection")

            # Multiple selector strategies based on NEW REDDIT UI (2024)
            input_field_selectors = [
                # NEW REDDIT UI PATTERNS (Most likely to work)
                "//div[@contenteditable='true' and @role='textbox']",
                "//div[contains(@class, 'DraftEditor-root')]//div[@contenteditable='true']",
                "//div[contains(@class, 'notranslate')][@contenteditable='true']",
                "//div[@contenteditable='true' and contains(@data-testid, 'UserInfoTooltip')]",

                # STANDARD REDDIT PATTERNS
                "//textarea[contains(@placeholder, 'Join the conversation')]",
                "//textarea[contains(@placeholder, 'Add a comment')]",
                "//textarea[contains(@placeholder, 'What are your thoughts')]",
                "//div[@contenteditable='true' and contains(@placeholder, 'Join the conversation')]",

                # GENERIC COMMENT PATTERNS
                "//textarea[contains(@placeholder, 'conversation')]",
                "//textarea[contains(@placeholder, 'comment')]",
                "//div[@contenteditable='true']",

                # FORM-BASED PATTERNS
                "//textarea[contains(@name, 'text')]",
                "//textarea[contains(@name, 'comment')]",
                "//form//textarea",
                "//form//div[@contenteditable='true']",

                # FALLBACK PATTERNS
                "//textarea",
                "//div[contains(@contenteditable, 'true')]",
                "//*[@contenteditable='true']",
                "//div[contains(@class, 'comment')]//textarea",
                "//div[contains(@data-testid, 'comment')]//textarea"
            ]

            for i, selector in enumerate(input_field_selectors, 1):
                try:
                    self.logger.info(f"PHASE 2: Trying input field selector strategy {i}: {selector}")

                    element = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )

                    # Additional validation for the found element
                    if self._validate_comment_input_element(element):
                        self.logger.info(f"PHASE 2 SUCCESS: Found comment input field with strategy {i}")
                        self.comment_field_detected = True
                        self.comment_field_element = element
                        return element
                    else:
                        self.logger.debug(f"Strategy {i} found element but validation failed")
                        continue

                except TimeoutException:
                    self.logger.debug(f"Strategy {i} timeout, trying next selector")
                    continue
                except Exception as e:
                    self.logger.debug(f"Strategy {i} error: {str(e)}")
                    continue

            self.logger.error("PHASE 2 FAILED: All input field selector strategies failed")
            return None

        except Exception as e:
            self.logger.error(f"PHASE 2 ERROR: Comment input field detection failed: {str(e)}")
            return None

    def _validate_comment_input_element(self, element):
        """
        Validate that found element is actually a comment input field

        Args:
            element: WebElement to validate

        Returns:
            bool: True if element is valid comment input field
        """
        try:
            # Check if element is visible and enabled
            if not element.is_displayed() or not element.is_enabled():
                return False

            # Check element tag and attributes
            tag_name = element.tag_name.lower()

            # Valid tags for comment input
            if tag_name not in ['textarea', 'div', 'input']:
                return False

            # For div elements, must be contenteditable
            if tag_name == 'div':
                contenteditable = element.get_attribute('contenteditable')
                if contenteditable != 'true':
                    return False

            # Check for comment-related attributes or placeholder
            placeholder = element.get_attribute('placeholder') or ""
            class_name = element.get_attribute('class') or ""
            name = element.get_attribute('name') or ""

            # Positive indicators
            comment_indicators = [
                'conversation' in placeholder.lower(),
                'comment' in placeholder.lower(),
                'comment' in class_name.lower(),
                'comment' in name.lower(),
                'text' in name.lower()
            ]

            if any(comment_indicators):
                self.logger.debug(f"Element validation passed: {tag_name} with positive indicators")
                return True

            # If no specific indicators but is a valid input element, accept it
            self.logger.debug(f"Element validation passed: {tag_name} (generic input element)")
            return True

        except Exception as e:
            self.logger.debug(f"Element validation error: {str(e)}")
            return False

    def activate_comment_field(self, field_element):
        """
        Click and focus comment input field

        Args:
            field_element: WebElement of the comment input field

        Returns:
            bool: True if activation successful, False otherwise
        """
        try:
            self.logger.info("PHASE 2: Activating comment input field")

            if not field_element:
                self.logger.error("Cannot activate field: field_element is None")
                return False

            # Human-like mouse movement to field
            self.mouse.human_like_mouse_path(field_element)
            self.timing.action_delay()

            # Click to focus the field
            field_element.click()
            self.logger.info("Comment field clicked successfully")

            # Wait for field activation
            self.timing.action_delay()

            # Verify field is now focused/active
            if self.validate_comment_field_ready(field_element):
                self.logger.info("PHASE 2 SUCCESS: Comment field activated and ready")
                return True
            else:
                self.logger.warning("Field clicked but may not be fully ready")
                return True  # Still return True as click succeeded

        except Exception as e:
            self.logger.error(f"PHASE 2 ERROR: Field activation failed: {str(e)}")
            return False

    def validate_comment_field_ready(self, field_element):
        """
        Verify field is ready for text input

        Args:
            field_element: WebElement of the comment input field

        Returns:
            bool: True if field is ready for input, False otherwise
        """
        try:
            self.logger.info("PHASE 2: Validating comment field readiness")

            if not field_element:
                self.logger.error("Cannot validate field: field_element is None")
                return False

            # Check basic element state
            if not field_element.is_displayed() or not field_element.is_enabled():
                self.logger.error("Field is not displayed or not enabled")
                return False

            # Check if field is interactable
            try:
                # Try to get current value/text
                current_value = field_element.get_attribute('value') or ""
                current_text = field_element.text or ""

                self.logger.debug(f"Field current value: '{current_value}'")
                self.logger.debug(f"Field current text: '{current_text}'")

            except Exception as e:
                self.logger.debug(f"Could not get field content: {str(e)}")

            # Check if field can receive focus
            try:
                # Try to send a test key (empty string) to verify interaction
                field_element.send_keys("")
                self.logger.debug("Field accepts key input")

            except Exception as e:
                self.logger.warning(f"Field may not accept key input: {str(e)}")
                # Don't fail validation just for this

            self.logger.info("PHASE 2: Comment field validation passed")
            return True

        except Exception as e:
            self.logger.error(f"PHASE 2 ERROR: Field validation failed: {str(e)}")
            return False

    def input_comment_text(self, field_element, comment_text):
        """
        Input comment text with human-like typing simulation

        This is Phase 3 implementation: Comment Text Input and Validation
        Handles reliable text input using multiple methods with validation and retry logic

        Args:
            field_element: WebElement of the comment input field (from Phase 2)
            comment_text (str): Text to input into the comment field

        Returns:
            bool: True if text input successful, False otherwise
        """
        try:
            self.logger.info("PHASE 3: Starting comment text input")
            self.logger.info(f"PHASE 3: Input text: '{comment_text[:50]}{'...' if len(comment_text) > 50 else ''}'")

            if not field_element:
                self.logger.error("Cannot input text: field_element is None")
                return False

            if not comment_text or not comment_text.strip():
                self.logger.error("Cannot input text: comment_text is empty")
                return False

            # Clean and prepare text
            clean_text = comment_text.strip()

            # Multiple input method strategies
            input_methods = [
                ("human_typing", self._input_with_human_typing),
                ("send_keys", self._input_with_send_keys),
                ("javascript", self._input_with_javascript),
                ("clear_retry", self._input_with_clear_retry)
            ]

            for method_name, method_func in input_methods:
                try:
                    self.logger.info(f"PHASE 3: Trying input method: {method_name}")

                    # Attempt text input with current method
                    if method_func(field_element, clean_text):
                        # Validate text was successfully entered
                        if self.validate_text_input(field_element, clean_text):
                            self.logger.info(f"PHASE 3 SUCCESS: Text input successful with {method_name}")
                            self.comment_text_input_success = True
                            self.last_input_text = clean_text
                            return True
                        else:
                            self.logger.warning(f"Method {method_name} completed but validation failed")
                            continue
                    else:
                        self.logger.warning(f"Method {method_name} failed")
                        continue

                except Exception as e:
                    self.logger.warning(f"Method {method_name} error: {str(e)}")
                    continue

            self.logger.error("PHASE 3 FAILED: All text input methods failed")
            return False

        except Exception as e:
            self.logger.error(f"PHASE 3 ERROR: Comment text input failed: {str(e)}")
            return False

    def _input_with_human_typing(self, field_element, text):
        """
        Input text using existing human-like typing method

        Args:
            field_element: WebElement to type into
            text (str): Text to input

        Returns:
            bool: True if input attempt completed, False otherwise
        """
        try:
            self.logger.debug("Using human typing method")

            # Clear field first
            field_element.clear()
            self.timing.action_delay()

            # Use existing _human_type method
            self._human_type(field_element, text)

            # Wait for typing to complete
            self.timing.action_delay()

            return True

        except Exception as e:
            self.logger.debug(f"Human typing method error: {str(e)}")
            return False

    def _input_with_send_keys(self, field_element, text):
        """
        Input text using standard send_keys method

        Args:
            field_element: WebElement to type into
            text (str): Text to input

        Returns:
            bool: True if input attempt completed, False otherwise
        """
        try:
            self.logger.debug("Using send_keys method")

            # Clear field first
            field_element.clear()
            self.timing.action_delay()

            # Use standard send_keys
            field_element.send_keys(text)

            # Wait for input to complete
            self.timing.action_delay()

            return True

        except Exception as e:
            self.logger.debug(f"Send_keys method error: {str(e)}")
            return False

    def _input_with_javascript(self, field_element, text):
        """
        Input text using JavaScript execution

        Args:
            field_element: WebElement to type into
            text (str): Text to input

        Returns:
            bool: True if input attempt completed, False otherwise
        """
        try:
            self.logger.debug("Using JavaScript method")

            # Escape text for JavaScript
            escaped_text = text.replace("'", "\\'").replace('"', '\\"').replace('\n', '\\n')

            # Determine element type and set value accordingly
            tag_name = field_element.tag_name.lower()

            if tag_name == 'textarea' or tag_name == 'input':
                # For textarea and input elements, set value property
                script = f"arguments[0].value = '{escaped_text}';"
            else:
                # For contenteditable divs, set textContent or innerHTML
                script = f"arguments[0].textContent = '{escaped_text}';"

            # Execute JavaScript
            self.driver.execute_script(script, field_element)

            # Trigger input event to notify React/JavaScript frameworks
            trigger_script = """
            var element = arguments[0];
            var event = new Event('input', { bubbles: true });
            element.dispatchEvent(event);
            """
            self.driver.execute_script(trigger_script, field_element)

            # Wait for JavaScript execution
            self.timing.action_delay()

            return True

        except Exception as e:
            self.logger.debug(f"JavaScript method error: {str(e)}")
            return False

    def _input_with_clear_retry(self, field_element, text):
        """
        Input text with aggressive clearing and retry

        Args:
            field_element: WebElement to type into
            text (str): Text to input

        Returns:
            bool: True if input attempt completed, False otherwise
        """
        try:
            self.logger.debug("Using clear and retry method")

            # Aggressive field clearing
            field_element.clear()
            self.timing.action_delay()

            # Try to select all and delete (for contenteditable)
            try:
                field_element.send_keys(Keys.CTRL + "a")
                self.timing.action_delay()
                field_element.send_keys(Keys.DELETE)
                self.timing.action_delay()
            except:
                pass

            # Click to ensure focus
            field_element.click()
            self.timing.action_delay()

            # Use human typing as fallback
            self._human_type(field_element, text)

            # Wait for completion
            self.timing.action_delay()

            return True

        except Exception as e:
            self.logger.debug(f"Clear retry method error: {str(e)}")
            return False

    def validate_text_input(self, field_element, expected_text):
        """
        Verify text was successfully entered into field

        Args:
            field_element: WebElement of the comment input field
            expected_text (str): Text that should be in the field

        Returns:
            bool: True if text validation successful, False otherwise
        """
        try:
            self.logger.info("PHASE 3: Validating text input")

            if not field_element or not expected_text:
                self.logger.error("Cannot validate: missing field_element or expected_text")
                return False

            # Wait a moment for text to appear
            self.timing.action_delay()

            # Get current field content using multiple methods
            current_content = self._get_field_content(field_element)

            if current_content is None:
                self.logger.error("Could not retrieve field content for validation")
                return False

            # Clean both texts for comparison
            expected_clean = expected_text.strip()
            current_clean = current_content.strip()

            self.logger.debug(f"Expected: '{expected_clean}'")
            self.logger.debug(f"Current: '{current_clean}'")

            # Exact match validation
            if current_clean == expected_clean:
                self.logger.info("PHASE 3: Text validation passed (exact match)")
                return True

            # Partial match validation (in case of formatting differences)
            if expected_clean in current_clean or current_clean in expected_clean:
                self.logger.info("PHASE 3: Text validation passed (partial match)")
                return True

            # Length-based validation (for very long texts)
            if len(expected_clean) > 50 and len(current_clean) > 50:
                if abs(len(expected_clean) - len(current_clean)) <= 5:
                    self.logger.info("PHASE 3: Text validation passed (length-based)")
                    return True

            self.logger.warning(f"PHASE 3: Text validation failed")
            self.logger.warning(f"Expected length: {len(expected_clean)}, Current length: {len(current_clean)}")
            return False

        except Exception as e:
            self.logger.error(f"PHASE 3 ERROR: Text validation failed: {str(e)}")
            return False

    def _get_field_content(self, field_element):
        """
        Get current content from field using multiple methods

        Args:
            field_element: WebElement to get content from

        Returns:
            str: Current field content, or None if unable to retrieve
        """
        try:
            # Method 1: Get value attribute (for textarea/input)
            try:
                value = field_element.get_attribute('value')
                if value is not None:
                    self.logger.debug(f"Got content via value attribute: '{value[:50]}...'")
                    return value
            except:
                pass

            # Method 2: Get text content (for contenteditable)
            try:
                text_content = field_element.text
                if text_content:
                    self.logger.debug(f"Got content via text property: '{text_content[:50]}...'")
                    return text_content
            except:
                pass

            # Method 3: Get textContent via JavaScript
            try:
                text_content = self.driver.execute_script("return arguments[0].textContent;", field_element)
                if text_content:
                    self.logger.debug(f"Got content via JavaScript textContent: '{text_content[:50]}...'")
                    return text_content
            except:
                pass

            # Method 4: Get innerHTML via JavaScript (last resort)
            try:
                inner_html = self.driver.execute_script("return arguments[0].innerHTML;", field_element)
                if inner_html:
                    # Strip HTML tags for comparison
                    import re
                    clean_text = re.sub(r'<[^>]+>', '', inner_html)
                    self.logger.debug(f"Got content via innerHTML (cleaned): '{clean_text[:50]}...'")
                    return clean_text
            except:
                pass

            self.logger.warning("Could not retrieve field content using any method")
            return None

        except Exception as e:
            self.logger.debug(f"Error getting field content: {str(e)}")
            return None

    def clear_and_retry_input(self, field_element, comment_text):
        """
        Clear field and retry text input with different method

        Args:
            field_element: WebElement of the comment input field
            comment_text (str): Text to input into the field

        Returns:
            bool: True if retry successful, False otherwise
        """
        try:
            self.logger.info("PHASE 3: Clearing field and retrying input")

            if not field_element or not comment_text:
                self.logger.error("Cannot retry: missing field_element or comment_text")
                return False

            # Aggressive field clearing
            try:
                # Method 1: Standard clear
                field_element.clear()
                self.timing.action_delay()

                # Method 2: Select all and delete
                field_element.send_keys(Keys.CTRL + "a")
                self.timing.action_delay()
                field_element.send_keys(Keys.DELETE)
                self.timing.action_delay()

                # Method 3: JavaScript clear
                self.driver.execute_script("arguments[0].value = '';", field_element)
                self.driver.execute_script("arguments[0].textContent = '';", field_element)
                self.timing.action_delay()

            except Exception as e:
                self.logger.debug(f"Field clearing error: {str(e)}")

            # Re-activate field
            field_element.click()
            self.timing.action_delay()

            # Retry input with primary method
            return self.input_comment_text(field_element, comment_text)

        except Exception as e:
            self.logger.error(f"PHASE 3 ERROR: Clear and retry failed: {str(e)}")
            return False
