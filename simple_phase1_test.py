"""
Simple Phase 1 Test: Comment Navigation
Test the new navigate_to_comments_section functionality
"""

import sys
import os
import logging

# Add project root to path - same as existing tests
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def test_phase1_simple():
    """Simple test for Phase 1 functionality"""

    print("🚀 PHASE 1 SIMPLE TEST: Comment Navigation")
    print("=" * 50)

    try:
        # Test imports - same pattern as existing tests
        print("📦 Testing imports...")
        from reddit_bot.reddit_automation.comment_manager import CommentManager
        from reddit_bot.browser_setup.browser_config import BrowserConfigManager
        print("✅ Required modules imported successfully")

        # Test browser setup using existing browser manager
        print("🌐 Testing browser setup...")
        browser_manager = BrowserConfigManager()
        driver = browser_manager.create_browser_instance()

        if not driver:
            print("❌ Failed to create browser instance")
            return False

        print("✅ Browser setup successful")
        
        # Test CommentManager initialization
        print("🔧 Testing CommentManager initialization...")
        comment_manager = CommentManager(driver, "test@example.com")
        print("✅ CommentManager initialized")
        
        # Test navigation to Reddit post
        test_url = "https://www.reddit.com/r/testingground4bots/comments/1lgbc2b/test3/"
        print(f"🌐 Navigating to test URL: {test_url}")
        driver.get(test_url)
        
        # Wait for page load
        import time
        time.sleep(5)
        print("✅ Page loaded")
        
        # Test Phase 1: navigate_to_comments_section
        print("\n🎯 TESTING PHASE 1: navigate_to_comments_section()")
        print("-" * 50)
        
        result = comment_manager.navigate_to_comments_section(max_wait=10)
        
        if result:
            print("✅ PHASE 1 SUCCESS!")
            print(f"✅ Comments section accessible: {comment_manager.comments_section_accessible}")
            
            # Take screenshot
            driver.save_screenshot("phase1_success.png")
            print("📸 Screenshot saved: phase1_success.png")
            
        else:
            print("❌ PHASE 1 FAILED!")
            driver.save_screenshot("phase1_failure.png")
            print("📸 Failure screenshot saved: phase1_failure.png")
        
        # Keep browser open for inspection
        print("\n⏳ Browser will stay open for 30 seconds for inspection...")
        time.sleep(30)
        
        return result
        
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        try:
            driver.quit()
            print("🧹 Browser closed")
        except:
            pass

if __name__ == "__main__":
    success = test_phase1_simple()
    
    if success:
        print("\n🎉 PHASE 1 TEST PASSED!")
        print("✅ Ready for Phase 2 implementation")
    else:
        print("\n❌ PHASE 1 TEST FAILED!")
        print("🔧 Check logs and screenshots for debugging")
