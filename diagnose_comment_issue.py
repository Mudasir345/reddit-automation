#!/usr/bin/env python3
"""
COMPREHENSIVE REDDIT COMMENT ISSUE DIAGNOSTIC TOOL
Identifies exact reason why comment box detection is failing
"""

import sys
import os
import time
sys.path.append(os.path.join(os.path.dirname(__file__), 'reddit_bot'))

from reddit_bot.browser_setup.browser_config import BrowserConfigManager
from reddit_bot.login.reddit_login_manager import RedditLoginManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def diagnose_comment_issue():
    """Comprehensive diagnosis of comment box detection issue"""
    
    print("🔬 REDDIT COMMENT ISSUE DIAGNOSTIC TOOL")
    print("=" * 60)
    
    # Step 1: Setup browser
    print("\n🌐 Step 1: Setting up browser...")
    browser_manager = BrowserConfigManager()
    driver = browser_manager.create_browser_instance()
    
    if not driver:
        print("❌ Failed to create browser")
        return
    
    try:
        # Step 2: Load Reddit session
        print("\n📂 Step 2: Loading Reddit session...")
        login_manager = RedditLoginManager(driver, "arshuuu420@gmail.com")
        
        if login_manager.load_reddit_session():
            print("✅ Reddit session loaded")
        else:
            print("❌ No Reddit session found")
            return
        
        # Step 3: Navigate to test subreddit
        print("\n🎯 Step 3: Navigating to r/testingground4bots...")
        driver.get("https://www.reddit.com/r/testingground4bots/")
        time.sleep(5)
        
        # Step 4: Find a post to test
        print("\n🔍 Step 4: Finding a test post...")
        try:
            posts = driver.find_elements(By.XPATH, "//article")
            if posts:
                print(f"✅ Found {len(posts)} posts")
                
                # Get first post URL
                first_post = posts[0]
                try:
                    link_elem = first_post.find_element(By.XPATH, ".//a[contains(@href, '/comments/')]")
                    post_url = link_elem.get_attribute('href')
                    print(f"✅ First post URL: {post_url[:60]}...")
                    
                    # Step 5: Navigate to post
                    print(f"\n📄 Step 5: Navigating to post...")
                    driver.get(post_url)
                    time.sleep(5)
                    
                    # Step 6: Comprehensive comment field analysis
                    print(f"\n🔍 Step 6: COMPREHENSIVE COMMENT FIELD ANALYSIS")
                    print("-" * 50)
                    
                    # Test all possible comment field selectors
                    comment_selectors = [
                        ("//textarea[contains(@placeholder, 'Add a comment')]", "Add a comment placeholder"),
                        ("//textarea[contains(@placeholder, 'What are your thoughts')]", "What are your thoughts placeholder"),
                        ("//div[contains(@contenteditable, 'true')]", "Contenteditable div"),
                        ("//textarea[contains(@name, 'text')]", "Name=text textarea"),
                        ("//div[contains(@data-testid, 'comment')]//textarea", "Comment testid textarea"),
                        ("//form//textarea", "Form textarea"),
                        ("//div[contains(@class, 'usertext-edit')]//textarea", "Usertext-edit textarea"),
                        ("//textarea", "Any textarea"),
                        ("//input[@type='text']", "Text input"),
                        ("//div[contains(@class, 'comment')]", "Comment class div"),
                        ("//div[contains(@role, 'textbox')]", "Textbox role div"),
                        ("//div[contains(@aria-label, 'comment')]", "Comment aria-label"),
                        ("//button[contains(text(), 'Comment')]", "Comment button"),
                        ("//div[contains(@class, 'CommentCreate')]", "CommentCreate class"),
                        ("//div[contains(@data-testid, 'comment-submission')]", "Comment submission testid")
                    ]
                    
                    found_elements = []
                    
                    for selector, description in comment_selectors:
                        try:
                            elements = driver.find_elements(By.XPATH, selector)
                            if elements:
                                print(f"✅ {description}: {len(elements)} found")
                                for i, elem in enumerate(elements[:3]):  # Show first 3
                                    try:
                                        tag = elem.tag_name
                                        classes = elem.get_attribute('class') or 'No class'
                                        placeholder = elem.get_attribute('placeholder') or 'No placeholder'
                                        testid = elem.get_attribute('data-testid') or 'No testid'
                                        visible = elem.is_displayed()
                                        enabled = elem.is_enabled()
                                        
                                        print(f"   Element {i+1}: {tag}")
                                        print(f"     Classes: {classes[:50]}...")
                                        print(f"     Placeholder: {placeholder}")
                                        print(f"     TestID: {testid}")
                                        print(f"     Visible: {visible}, Enabled: {enabled}")
                                        
                                        if visible and enabled:
                                            found_elements.append((elem, selector, description))
                                        
                                    except Exception as e:
                                        print(f"     Error analyzing element: {str(e)}")
                            else:
                                print(f"❌ {description}: Not found")
                        except Exception as e:
                            print(f"❌ {description}: Error - {str(e)}")
                    
                    # Step 7: Test clickable elements
                    print(f"\n🖱️ Step 7: TESTING CLICKABLE ELEMENTS")
                    print("-" * 50)
                    
                    if found_elements:
                        print(f"Found {len(found_elements)} potentially usable elements")
                        
                        for i, (elem, selector, desc) in enumerate(found_elements[:3]):
                            print(f"\n🧪 Testing element {i+1}: {desc}")
                            try:
                                # Try to click and see what happens
                                elem.click()
                                time.sleep(2)
                                
                                # Check if any new elements appeared
                                new_textareas = driver.find_elements(By.XPATH, "//textarea")
                                new_inputs = driver.find_elements(By.XPATH, "//input[@type='text']")
                                
                                print(f"   After click - Textareas: {len(new_textareas)}, Text inputs: {len(new_inputs)}")
                                
                                # Try typing test text
                                try:
                                    elem.send_keys("Test comment")
                                    print(f"   ✅ Successfully typed test text")
                                    elem.clear()
                                except:
                                    print(f"   ❌ Could not type in element")
                                
                            except Exception as e:
                                print(f"   ❌ Could not interact with element: {str(e)}")
                    else:
                        print("❌ No usable comment elements found")
                    
                    # Step 8: Page source analysis
                    print(f"\n📄 Step 8: PAGE SOURCE ANALYSIS")
                    print("-" * 50)
                    
                    page_source = driver.page_source.lower()
                    
                    # Search for comment-related keywords
                    keywords = ['comment', 'reply', 'textarea', 'contenteditable', 'placeholder']
                    
                    for keyword in keywords:
                        count = page_source.count(keyword)
                        print(f"Keyword '{keyword}': {count} occurrences")
                    
                    # Step 9: Manual inspection pause
                    print(f"\n⏸️ Step 9: MANUAL INSPECTION")
                    print("-" * 50)
                    print(f"Browser is open on the post page")
                    print(f"Please manually inspect the page and look for:")
                    print(f"1. Comment input field")
                    print(f"2. Comment button")
                    print(f"3. Any forms or interactive elements")
                    print(f"4. Right-click and 'Inspect Element' on comment area")
                    
                    input("Press Enter after manual inspection...")
                    
                except Exception as e:
                    print(f"❌ Error getting post URL: {str(e)}")
            else:
                print("❌ No posts found")
        
        except Exception as e:
            print(f"❌ Error finding posts: {str(e)}")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
    
    finally:
        print(f"\n🧹 Cleaning up...")
        input("Press Enter to close browser...")
        driver.quit()
        print(f"✅ Browser closed")

if __name__ == "__main__":
    diagnose_comment_issue()
