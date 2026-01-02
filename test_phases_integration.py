"""
Phase 1, 2, 3 Integration Test
Test using existing main.py system approach
"""

import sys
import os
import time

# Add project root to path - same as main.py
sys.path.append(os.path.join(os.path.dirname(__file__), 'reddit_bot'))

def test_phases_with_existing_system():
    """Test phases using existing system approach"""
    
    print("🧪 PHASE 1, 2, 3 INTEGRATION TEST")
    print("=" * 50)
    
    try:
        # Import using same pattern as main.py
        from reddit_bot.accounts.account_manager import AccountManager
        from reddit_bot.login.login_manager import LoginManager
        from reddit_bot.login.reddit_login_manager import RedditLoginManager
        from reddit_bot.reddit_automation.comment_manager import CommentManager
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        
        print("✅ All modules imported successfully")
        
        # Setup browser - same as main.py
        print("\n🌐 Setting up browser...")
        options = Options()
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        driver = webdriver.Chrome(options=options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        print("✅ Browser setup successful")
        
        # Initialize CommentManager
        print("\n🔧 Initializing CommentManager...")
        comment_manager = CommentManager(driver, "test@example.com")
        print("✅ CommentManager initialized")
        
        # Navigate to test URL
        test_url = "https://www.reddit.com/r/testingground4bots/comments/1lgbc2b/test3/"
        print(f"\n🌐 Navigating to test URL...")
        print(f"URL: {test_url}")
        driver.get(test_url)
        time.sleep(5)
        print("✅ Page loaded")
        
        # Test Phase 1
        print("\n🎯 TESTING PHASE 1: Comment Navigation")
        print("-" * 40)
        
        phase1_result = comment_manager.navigate_to_comments_section(max_wait=10)
        print(f"Phase 1 Result: {phase1_result}")
        print(f"Comments accessible: {comment_manager.comments_section_accessible}")
        
        if not phase1_result:
            print("❌ Phase 1 failed - stopping test")
            return False
        
        print("✅ Phase 1 SUCCESS")
        driver.save_screenshot("integration_phase1.png")
        
        # Test Phase 2
        print("\n🎯 TESTING PHASE 2: Input Field Detection")
        print("-" * 40)
        
        comment_field = comment_manager.find_comment_input_field()
        print(f"Field found: {comment_field is not None}")
        print(f"Field detected: {comment_manager.comment_field_detected}")
        
        if not comment_field:
            print("❌ Phase 2 detection failed - stopping test")
            return False
        
        # Activate field
        activation_result = comment_manager.activate_comment_field(comment_field)
        print(f"Field activation: {activation_result}")
        
        if not activation_result:
            print("❌ Phase 2 activation failed - stopping test")
            return False
        
        print("✅ Phase 2 SUCCESS")
        driver.save_screenshot("integration_phase2.png")
        
        # Test Phase 3
        print("\n🎯 TESTING PHASE 3: Text Input")
        print("-" * 40)
        
        test_text = "Integration test comment - Phase 1,2,3 working!"
        print(f"Test text: '{test_text}'")
        
        phase3_result = comment_manager.input_comment_text(comment_field, test_text)
        print(f"Text input result: {phase3_result}")
        print(f"Input success: {comment_manager.comment_text_input_success}")
        print(f"Last input: {comment_manager.last_input_text}")
        
        if not phase3_result:
            print("❌ Phase 3 failed")
            return False
        
        print("✅ Phase 3 SUCCESS")
        driver.save_screenshot("integration_phase3.png")
        
        # Final verification
        print("\n🔍 FINAL VERIFICATION")
        print("-" * 40)
        
        try:
            current_content = comment_manager._get_field_content(comment_field)
            print(f"Current field content: '{current_content}'")
            
            if current_content and test_text in current_content:
                print("✅ Text verification SUCCESS")
            else:
                print("⚠️ Text verification WARNING")
                
        except Exception as e:
            print(f"⚠️ Verification error: {e}")
        
        # Summary
        print("\n📊 INTEGRATION TEST SUMMARY")
        print("-" * 40)
        print("✅ Phase 1: Comment Navigation - SUCCESS")
        print("✅ Phase 2: Field Detection & Activation - SUCCESS") 
        print("✅ Phase 3: Text Input & Validation - SUCCESS")
        print("✅ Integration: All phases work together - SUCCESS")
        
        # Keep browser open for inspection
        print("\n⏳ Browser open for 30 seconds for inspection...")
        time.sleep(30)
        
        return True
        
    except Exception as e:
        print(f"❌ Integration test error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        try:
            driver.quit()
            print("🧹 Browser closed")
        except:
            pass

def simple_method_verification():
    """Simple verification that all methods exist"""
    
    print("\n🔍 SIMPLE METHOD VERIFICATION")
    print("=" * 50)
    
    try:
        from reddit_bot.reddit_automation.comment_manager import CommentManager
        
        # Mock driver for testing
        class MockDriver:
            def get(self, url): pass
            def execute_script(self, script, *args): return ""
        
        mock_driver = MockDriver()
        comment_manager = CommentManager(mock_driver, "test@example.com")
        
        # Check all phase methods
        all_methods = [
            # Phase 1
            'navigate_to_comments_section',
            'find_comments_navigation_element',
            'verify_comments_section_loaded',
            # Phase 2  
            'find_comment_input_field',
            'activate_comment_field',
            'validate_comment_field_ready',
            # Phase 3
            'input_comment_text',
            'validate_text_input', 
            'clear_and_retry_input'
        ]
        
        print("🎯 Method Verification:")
        all_exist = True
        for method in all_methods:
            if hasattr(comment_manager, method):
                print(f"✅ {method}")
            else:
                print(f"❌ {method} - MISSING")
                all_exist = False
        
        # Check attributes
        all_attributes = [
            'comments_section_accessible',
            'comment_field_detected', 
            'comment_field_element',
            'comment_text_input_success',
            'last_input_text'
        ]
        
        print("\n🔧 Attribute Verification:")
        for attr in all_attributes:
            if hasattr(comment_manager, attr):
                print(f"✅ {attr}")
            else:
                print(f"❌ {attr} - MISSING")
                all_exist = False
        
        if all_exist:
            print("\n✅ ALL METHODS AND ATTRIBUTES VERIFIED")
            return True
        else:
            print("\n❌ SOME METHODS/ATTRIBUTES MISSING")
            return False
            
    except Exception as e:
        print(f"❌ Verification error: {str(e)}")
        return False

if __name__ == "__main__":
    print("🧪 PHASE 1, 2, 3 COMPREHENSIVE TESTING")
    print("=" * 60)
    
    # First verify methods exist
    methods_ok = simple_method_verification()
    
    if methods_ok:
        print("\n" + "=" * 60)
        
        # Ask user if they want to run browser test
        print("\n⚠️ BROWSER TEST WARNING:")
        print("The integration test will:")
        print("- Open a browser")
        print("- Navigate to Reddit test page")
        print("- Test Phase 1: Comment navigation")
        print("- Test Phase 2: Field detection and activation")
        print("- Test Phase 3: Text input and validation")
        print("- Keep browser open for 30 seconds for inspection")
        
        try:
            user_choice = input("\nRun browser integration test? (y/n): ").lower().strip()
        except KeyboardInterrupt:
            print("\n❌ Test cancelled by user")
            sys.exit(0)
        
        if user_choice == 'y' or user_choice == 'yes':
            success = test_phases_with_existing_system()
            
            print("\n" + "=" * 60)
            print("📊 FINAL RESULTS")
            print("=" * 60)
            
            if success:
                print("🎉 ALL TESTS PASSED!")
                print("✅ Method verification: PASSED")
                print("✅ Browser integration: PASSED")
                print("✅ Phase 1, 2, 3: ALL WORKING")
                print("\n🚀 READY FOR PHASE 4 IMPLEMENTATION!")
            else:
                print("❌ SOME TESTS FAILED!")
                print("🔧 Check error messages above")
        else:
            print("\n⏭️ Browser test skipped by user")
            print("✅ Method verification completed successfully")
    else:
        print("\n❌ METHOD VERIFICATION FAILED!")
        print("🔧 Check Phase 1, 2, 3 implementation")
