"""
Reddit Post Manager for Reddit Automation Bot
Handles automated posting to Reddit using existing browser and login system
"""

import time
import random
import logging
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# Import existing system components
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from human_behavior.timing import TimingManager
from human_behavior.mouse_movement import MouseMovement


class PostManager:
    """
    Manages Reddit post creation and submission using existing browser infrastructure
    """
    
    def __init__(self, driver, account_email):
        """
        Initialize Post Manager
        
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
        
        # Post creation state
        self.current_subreddit = None
        self.post_title = None
        self.post_content = None
        self.post_created = False
        
    def navigate_to_subreddit(self, subreddit_name):
        """
        Navigate to specific subreddit
        
        Args:
            subreddit_name (str): Name of subreddit (without r/)
            
        Returns:
            bool: True if navigation successful, False otherwise
        """
        try:
            self.logger.info(f"Navigating to r/{subreddit_name}")
            
            # Construct subreddit URL
            subreddit_url = f"https://www.reddit.com/r/{subreddit_name}/"
            
            # Navigate to subreddit
            self.driver.get(subreddit_url)
            
            # Human-like page load wait
            self.timing.page_load_wait()
            
            # Verify we're on the correct subreddit
            try:
                # Wait for subreddit header or content to load
                WebDriverWait(self.driver, 15).until(
                    EC.any_of(
                        EC.presence_of_element_located((By.XPATH, f"//h1[contains(text(), 'r/{subreddit_name}')]")),
                        EC.presence_of_element_located((By.XPATH, "//div[contains(@class, 'subreddit')]")),
                        EC.presence_of_element_located((By.XPATH, "//div[contains(@data-testid, 'subreddit')]")),
                        EC.presence_of_element_located((By.XPATH, "//main"))
                    )
                )
                
                self.current_subreddit = subreddit_name
                self.logger.info(f"Successfully navigated to r/{subreddit_name}")
                
                # Random mouse movement to simulate human behavior
                self.mouse.random_mouse_movement()
                
                return True
                
            except TimeoutException:
                self.logger.error(f"Failed to verify navigation to r/{subreddit_name}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error navigating to subreddit: {str(e)}")
            return False
    
    def create_post(self, title, content):
        """
        Create a new post with title and content
        
        Args:
            title (str): Post title
            content (str): Post content/body
            
        Returns:
            bool: True if post creation successful, False otherwise
        """
        try:
            self.logger.info(f"Creating post: '{title[:50]}...'")
            
            # Store post data
            self.post_title = title
            self.post_content = content
            
            # Look for "Create Post" button with multiple selectors
            create_post_selectors = [
                (By.XPATH, "//button[contains(text(), 'Create Post')]"),
                (By.XPATH, "//a[contains(text(), 'Create Post')]"),
                (By.XPATH, "//button[contains(@aria-label, 'Create Post')]"),
                (By.XPATH, "//div[contains(text(), 'Create Post')]"),
                (By.CSS_SELECTOR, "[data-testid='create-post-button']"),
                (By.CSS_SELECTOR, "button[aria-label*='Create']"),
                (By.XPATH, "//button[contains(@class, 'create') or contains(@class, 'post')]"),
                (By.XPATH, "//a[contains(@href, 'submit')]")
            ]
            
            create_button = None
            for selector_type, selector in create_post_selectors:
                try:
                    create_button = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((selector_type, selector))
                    )
                    self.logger.info(f"Found create post button with selector: {selector}")
                    break
                except TimeoutException:
                    continue
            
            if not create_button:
                self.logger.error("Could not find Create Post button")
                return False
            
            # Human-like mouse movement to button
            self.mouse.human_like_mouse_path(create_button)
            self.timing.action_delay()
            
            # Click create post button
            create_button.click()
            self.logger.info("Clicked Create Post button")
            
            # Wait for post creation form
            self.timing.page_load_wait()
            
            # Fill in post title
            if not self._fill_post_title(title):
                return False
            
            # Fill in post content
            if not self._fill_post_content(content):
                return False
            
            self.post_created = True
            self.logger.info("Post creation form filled successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Error creating post: {str(e)}")
            return False
    
    def _fill_post_title(self, title):
        """Fill post title field"""
        try:
            # Look for title input field
            title_selectors = [
                (By.XPATH, "//input[@placeholder='Title']"),
                (By.XPATH, "//input[contains(@placeholder, 'title')]"),
                (By.XPATH, "//textarea[@placeholder='Title']"),
                (By.CSS_SELECTOR, "input[name='title']"),
                (By.CSS_SELECTOR, "textarea[name='title']"),
                (By.XPATH, "//div[contains(@contenteditable, 'true')]//input"),
                (By.XPATH, "//input[@type='text'][1]")
            ]
            
            title_field = None
            for selector_type, selector in title_selectors:
                try:
                    title_field = WebDriverWait(self.driver, 5).until(
                        EC.presence_of_element_located((selector_type, selector))
                    )
                    break
                except TimeoutException:
                    continue
            
            if not title_field:
                self.logger.error("Could not find title input field")
                return False
            
            # Clear field and type title with human-like behavior
            title_field.clear()
            self.timing.action_delay()
            
            # Human-like typing
            self._human_type(title_field, title)
            
            self.logger.info("Post title filled successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Error filling post title: {str(e)}")
            return False
    
    def _fill_post_content(self, content):
        """Fill post content/body field"""
        try:
            # Look for content/body field
            content_selectors = [
                (By.XPATH, "//textarea[@placeholder='Text (optional)']"),
                (By.XPATH, "//textarea[contains(@placeholder, 'text')]"),
                (By.XPATH, "//div[@contenteditable='true']"),
                (By.CSS_SELECTOR, "textarea[name='text']"),
                (By.CSS_SELECTOR, "textarea[name='body']"),
                (By.XPATH, "//textarea[contains(@class, 'content')]"),
                (By.XPATH, "//div[contains(@role, 'textbox')]")
            ]
            
            content_field = None
            for selector_type, selector in content_selectors:
                try:
                    content_field = WebDriverWait(self.driver, 5).until(
                        EC.presence_of_element_located((selector_type, selector))
                    )
                    break
                except TimeoutException:
                    continue
            
            if not content_field:
                self.logger.info("No content field found (text posts may be optional)")
                return True  # Content might be optional
            
            # Clear field and type content
            if content_field.tag_name == 'textarea':
                content_field.clear()
            else:
                content_field.click()
                content_field.send_keys(Keys.CONTROL + "a")
                content_field.send_keys(Keys.DELETE)
            
            self.timing.action_delay()
            
            # Human-like typing
            self._human_type(content_field, content)
            
            self.logger.info("Post content filled successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Error filling post content: {str(e)}")
            return True  # Continue even if content fails (might be optional)
    
    def submit_post(self):
        """
        Submit the created post
        
        Returns:
            bool: True if submission successful, False otherwise
        """
        try:
            if not self.post_created:
                self.logger.error("No post created to submit")
                return False
            
            self.logger.info("Submitting post...")
            
            # Look for submit/post button
            submit_selectors = [
                (By.XPATH, "//button[contains(text(), 'Post')]"),
                (By.XPATH, "//button[contains(text(), 'Submit')]"),
                (By.XPATH, "//button[@type='submit']"),
                (By.CSS_SELECTOR, "button[aria-label*='Post']"),
                (By.CSS_SELECTOR, "button[aria-label*='Submit']"),
                (By.XPATH, "//button[contains(@class, 'submit')]"),
                (By.XPATH, "//input[@type='submit']")
            ]
            
            submit_button = None
            for selector_type, selector in submit_selectors:
                try:
                    submit_button = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((selector_type, selector))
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
            
            # Submit the post
            submit_button.click()
            self.logger.info("Post submitted successfully")
            
            # Wait for submission to complete
            self.timing.page_load_wait()
            
            # Reset state
            self.post_created = False
            self.post_title = None
            self.post_content = None
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error submitting post: {str(e)}")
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
