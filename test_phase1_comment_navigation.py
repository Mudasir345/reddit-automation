"""
PHASE 1 TEST: Comment Form Access Foundation
Test the navigate_to_comments_section functionality
"""

import sys
import os
import time
import logging

# Add project paths - same as main.py
sys.path.append(os.path.join(os.path.dirname(__file__), 'reddit_bot'))

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def test_phase1_comment_navigation():
    """Test Phase 1: Comment Form Access Foundation"""
    
    print("🚀 STARTING PHASE 1 TEST: Comment Form Access Foundation")
    print("=" * 70)
    
    try:
        # Import required modules
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        from reddit_bot.reddit_automation.comment_manager import CommentManager
        
        print("✅ Successfully imported required modules")
        
        # Setup Chrome driver
        chrome_options = Options()
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        print("🔧 Setting up Chrome WebDriver...")
        driver = webdriver.Chrome(options=chrome_options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        print("✅ Chrome WebDriver setup complete")
        
        # Initialize CommentManager
        print("🔧 Initializing CommentManager...")
        comment_manager = CommentManager(driver, "test@example.com")
        print("✅ CommentManager initialized")
        
        # Test URL from our analysis
        test_url = "https://www.reddit.com/r/testingground4bots/comments/1lgbc2b/test3/"
        
        print(f"🌐 Navigating to test URL: {test_url}")
        driver.get(test_url)
        time.sleep(3)  # Allow page to load
        print("✅ Page loaded successfully")
        
        # Test Phase 1: Navigate to comments section
        print("\n🎯 TESTING PHASE 1: navigate_to_comments_section()")
        print("-" * 50)
        
        result = comment_manager.navigate_to_comments_section(max_wait=10)
        
        if result:
            print("✅ PHASE 1 SUCCESS: Comments section navigation completed!")
            print(f"✅ Comments section accessible: {comment_manager.comments_section_accessible}")
            
            # Additional verification
            print("\n🔍 ADDITIONAL VERIFICATION:")
            print("-" * 30)
            
            # Check current URL
            current_url = driver.current_url
            print(f"📍 Current URL: {current_url}")
            
            # Check if we can find comment input field (future phases target)
            try:
                from selenium.webdriver.common.by import By
                from selenium.webdriver.support.ui import WebDriverWait
                from selenium.webdriver.support import expected_conditions as EC
                
                comment_field = WebDriverWait(driver, 5).until(
                    EC.presence_of_element_located((By.XPATH, "//textarea[contains(@placeholder, 'Join the conversation')]"))
                )
                print("✅ BONUS: Comment input field is now visible!")
                print(f"📝 Comment field placeholder: {comment_field.get_attribute('placeholder')}")
                
            except Exception as e:
                print(f"⚠️ Comment input field not immediately visible: {e}")
                print("   (This is expected - field detection is Phase 2)")
            
            # Take screenshot for verification
            screenshot_path = "phase1_test_success.png"
            driver.save_screenshot(screenshot_path)
            print(f"📸 Screenshot saved: {screenshot_path}")
            
        else:
            print("❌ PHASE 1 FAILED: Comments section navigation failed!")
            
            # Take screenshot for debugging
            screenshot_path = "phase1_test_failure.png"
            driver.save_screenshot(screenshot_path)
            print(f"📸 Failure screenshot saved: {screenshot_path}")
        
        # Keep browser open for manual inspection
        print("\n⏳ Keeping browser open for 30 seconds for manual inspection...")
        time.sleep(30)
        
        print("\n📊 PHASE 1 TEST SUMMARY:")
        print("=" * 40)
        print(f"✅ Navigation Result: {'SUCCESS' if result else 'FAILED'}")
        print(f"✅ Comments Accessible: {comment_manager.comments_section_accessible}")
        print(f"📍 Final URL: {driver.current_url}")
        
        return result
        
    except Exception as e:
        print(f"❌ CRITICAL ERROR in Phase 1 test: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        try:
            driver.quit()
            print("🔧 WebDriver closed successfully")
        except:
            pass

if __name__ == "__main__":
    success = test_phase1_comment_navigation()
    
    if success:
        print("\n🎉 PHASE 1 TEST COMPLETED SUCCESSFULLY!")
        print("✅ Ready to proceed to Phase 2: Comment Input Field Detection")
    else:
        print("\n❌ PHASE 1 TEST FAILED!")
        print("🔧 Review logs and screenshots for debugging")
    
    print("\n" + "=" * 70)
    print("PHASE 1 TESTING COMPLETE")
