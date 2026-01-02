#!/usr/bin/env python3
"""
ADVANCED REDDIT COMMENT DIAGNOSIS
Analyzes Reddit's new UI structure for comment functionality
"""

import sys
import os
import time
import json
sys.path.append(os.path.join(os.path.dirname(__file__), 'reddit_bot'))

from reddit_bot.browser_setup.browser_config import BrowserConfigManager
from reddit_bot.login.reddit_login_manager import RedditLoginManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains

def advanced_comment_diagnosis():
    """Advanced diagnosis of Reddit's new comment system"""
    
    print("🔬 ADVANCED REDDIT COMMENT DIAGNOSIS")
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
        
        # Step 3: Navigate to a known post
        print("\n🎯 Step 3: Navigating to test post...")
        test_url = "https://www.reddit.com/r/testingground4bots/comments/1lgbc2b/test3/"
        driver.get(test_url)
        time.sleep(5)
        
        # Step 4: Analyze page structure
        print("\n🔍 Step 4: ANALYZING PAGE STRUCTURE")
        print("-" * 50)
        
        # Check if we need to scroll or click to reveal comment box
        print("Checking for comment reveal triggers...")
        
        # Look for "Add a comment" or similar text
        comment_triggers = [
            "//div[contains(text(), 'Add a comment')]",
            "//div[contains(text(), 'Comment')]", 
            "//span[contains(text(), 'Add a comment')]",
            "//button[contains(text(), 'Add a comment')]",
            "//div[contains(@class, 'comment-form')]",
            "//div[contains(@class, 'CommentForm')]",
            "//div[contains(@data-testid, 'comment')]"
        ]
        
        for trigger in comment_triggers:
            try:
                elements = driver.find_elements(By.XPATH, trigger)
                if elements:
                    print(f"✅ Found trigger: {trigger} ({len(elements)} elements)")
                    for i, elem in enumerate(elements[:2]):
                        try:
                            text = elem.text.strip()
                            classes = elem.get_attribute('class')
                            print(f"   Element {i+1}: '{text}' | Classes: {classes[:50]}...")
                            
                            # Try clicking this element
                            print(f"   🖱️ Trying to click element {i+1}...")
                            driver.execute_script("arguments[0].scrollIntoView(true);", elem)
                            time.sleep(1)
                            elem.click()
                            time.sleep(3)
                            
                            # Check if new elements appeared
                            new_textareas = driver.find_elements(By.XPATH, "//textarea")
                            new_inputs = driver.find_elements(By.XPATH, "//input[@type='text']")
                            new_contenteditable = driver.find_elements(By.XPATH, "//*[@contenteditable='true']")
                            
                            print(f"   After click: Textareas={len(new_textareas)}, Inputs={len(new_inputs)}, Contenteditable={len(new_contenteditable)}")
                            
                            if new_textareas or new_inputs or new_contenteditable:
                                print(f"   ✅ SUCCESS! Comment field appeared after clicking")
                                
                                # Analyze the new elements
                                all_new = new_textareas + new_inputs + new_contenteditable
                                for j, new_elem in enumerate(all_new):
                                    try:
                                        tag = new_elem.tag_name
                                        classes = new_elem.get_attribute('class') or 'No class'
                                        placeholder = new_elem.get_attribute('placeholder') or 'No placeholder'
                                        visible = new_elem.is_displayed()
                                        enabled = new_elem.is_enabled()
                                        
                                        print(f"     New Element {j+1}: {tag}")
                                        print(f"       Classes: {classes}")
                                        print(f"       Placeholder: {placeholder}")
                                        print(f"       Visible: {visible}, Enabled: {enabled}")
                                        
                                        if visible and enabled:
                                            # Try typing in this element
                                            try:
                                                new_elem.clear()
                                                new_elem.send_keys("Test comment from bot")
                                                print(f"       ✅ Successfully typed in this element!")
                                                
                                                # Look for submit button
                                                submit_buttons = driver.find_elements(By.XPATH, "//button[contains(text(), 'Comment') or contains(text(), 'Reply') or contains(text(), 'Submit')]")
                                                print(f"       Submit buttons found: {len(submit_buttons)}")
                                                
                                                for k, btn in enumerate(submit_buttons):
                                                    btn_text = btn.text.strip()
                                                    btn_enabled = btn.is_enabled()
                                                    print(f"         Button {k+1}: '{btn_text}' (Enabled: {btn_enabled})")
                                                
                                                # Clear the test text
                                                new_elem.clear()
                                                
                                                return {
                                                    'success': True,
                                                    'trigger_selector': trigger,
                                                    'comment_field_tag': tag,
                                                    'comment_field_classes': classes,
                                                    'comment_field_placeholder': placeholder,
                                                    'submit_buttons': len(submit_buttons)
                                                }
                                                
                                            except Exception as e:
                                                print(f"       ❌ Could not type: {str(e)}")
                                    
                                    except Exception as e:
                                        print(f"     Error analyzing new element: {str(e)}")
                            
                        except Exception as e:
                            print(f"   ❌ Error clicking element: {str(e)}")
                            
            except Exception as e:
                print(f"❌ Error with trigger {trigger}: {str(e)}")
        
        # Step 5: Try scrolling to bottom to reveal comment form
        print(f"\n📜 Step 5: TRYING SCROLL TO REVEAL COMMENT FORM")
        print("-" * 50)
        
        # Scroll to bottom of page
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(3)
        
        # Check again for comment elements
        textareas = driver.find_elements(By.XPATH, "//textarea")
        inputs = driver.find_elements(By.XPATH, "//input[@type='text']")
        contenteditable = driver.find_elements(By.XPATH, "//*[@contenteditable='true']")
        
        print(f"After scroll - Textareas: {len(textareas)}, Inputs: {len(inputs)}, Contenteditable: {len(contenteditable)}")
        
        # Step 6: Check if we need to be logged in differently
        print(f"\n🔐 Step 6: CHECKING LOGIN STATUS")
        print("-" * 50)
        
        # Look for login indicators
        login_indicators = driver.find_elements(By.XPATH, "//a[contains(@href, 'login')] | //button[contains(text(), 'Log In')] | //div[contains(text(), 'Log in')]")
        
        if login_indicators:
            print(f"⚠️ Found {len(login_indicators)} login indicators - may not be properly logged in")
        else:
            print(f"✅ No login prompts found - appears to be logged in")
        
        # Check for user menu
        user_menu = driver.find_elements(By.XPATH, "//div[contains(@class, 'user')] | //button[contains(@aria-label, 'User')] | //div[contains(@data-testid, 'user')]")
        print(f"User menu elements found: {len(user_menu)}")
        
        # Step 7: Manual inspection with detailed instructions
        print(f"\n⏸️ Step 7: MANUAL INSPECTION WITH DETAILED INSTRUCTIONS")
        print("-" * 50)
        print(f"Browser is open on: {driver.current_url}")
        print(f"\nPlease do the following:")
        print(f"1. Look for any 'Add a comment' or comment input area")
        print(f"2. Try clicking on different areas to see if comment box appears")
        print(f"3. Check if you need to scroll down to see comment form")
        print(f"4. Right-click on comment area and select 'Inspect Element'")
        print(f"5. Look for the exact HTML structure of comment input")
        print(f"6. Note down the exact selector path")
        
        input("\nPress Enter after manual inspection...")
        
        return {'success': False, 'manual_inspection_required': True}
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return {'success': False, 'error': str(e)}
    
    finally:
        print(f"\n🧹 Cleaning up...")
        input("Press Enter to close browser...")
        driver.quit()
        print(f"✅ Browser closed")

if __name__ == "__main__":
    result = advanced_comment_diagnosis()
    print(f"\n📊 DIAGNOSIS RESULT:")
    print(json.dumps(result, indent=2))
