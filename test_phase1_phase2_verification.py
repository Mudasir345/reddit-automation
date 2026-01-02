"""
COMPREHENSIVE PHASE 1 & 2 TESTING
Test both comment navigation and input field detection
"""

import sys
import os
import time
import logging

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def test_phase1_and_phase2():
    """Test both Phase 1 and Phase 2 functionality together"""
    
    print("🚀 COMPREHENSIVE PHASE 1 & 2 TESTING")
    print("=" * 60)
    
    driver = None
    
    try:
        # Step 1: Test imports and structure
        print("\n📦 STEP 1: Testing imports and structure...")
        from reddit_bot.reddit_automation.comment_manager import CommentManager
        from reddit_bot.browser_setup.browser_config import BrowserConfigManager
        print("✅ All required modules imported successfully")
        
        # Step 2: Initialize browser
        print("\n🌐 STEP 2: Initializing browser...")
        browser_manager = BrowserConfigManager()
        driver = browser_manager.create_browser_instance()
        
        if not driver:
            print("❌ Failed to create browser instance")
            return False
            
        print("✅ Browser initialized successfully")
        
        # Step 3: Initialize CommentManager
        print("\n🔧 STEP 3: Initializing CommentManager...")
        comment_manager = CommentManager(driver, "test@example.com")
        print("✅ CommentManager initialized")
        
        # Check Phase 1 & 2 methods exist
        phase1_methods = ['navigate_to_comments_section', 'find_comments_navigation_element', 'verify_comments_section_loaded']
        phase2_methods = ['find_comment_input_field', 'activate_comment_field', 'validate_comment_field_ready']
        
        print("\n🔍 Checking Phase 1 methods...")
        for method in phase1_methods:
            if hasattr(comment_manager, method):
                print(f"✅ Phase 1 method {method} exists")
            else:
                print(f"❌ Phase 1 method {method} missing")
                return False
        
        print("\n🔍 Checking Phase 2 methods...")
        for method in phase2_methods:
            if hasattr(comment_manager, method):
                print(f"✅ Phase 2 method {method} exists")
            else:
                print(f"❌ Phase 2 method {method} missing")
                return False
        
        # Step 4: Navigate to test URL
        test_url = "https://www.reddit.com/r/testingground4bots/comments/1lgbc2b/test3/"
        print(f"\n🌐 STEP 4: Navigating to test URL...")
        print(f"URL: {test_url}")
        driver.get(test_url)
        time.sleep(5)  # Allow page to load
        print("✅ Page loaded successfully")
        
        # Step 5: Test Phase 1 - Navigate to comments section
        print("\n🎯 STEP 5: TESTING PHASE 1 - Comment Navigation")
        print("-" * 50)
        
        # Check initial state
        print(f"Initial comments_section_accessible: {comment_manager.comments_section_accessible}")
        
        # Execute Phase 1
        phase1_result = comment_manager.navigate_to_comments_section(max_wait=10)
        
        print(f"\nPhase 1 Result: {phase1_result}")
        print(f"Comments section accessible: {comment_manager.comments_section_accessible}")
        
        if phase1_result:
            print("✅ PHASE 1 SUCCESS: Comments section navigation completed!")
            
            # Take screenshot after Phase 1
            driver.save_screenshot("phase1_success_verification.png")
            print("📸 Phase 1 screenshot saved: phase1_success_verification.png")
            
        else:
            print("❌ PHASE 1 FAILED: Comments section navigation failed!")
            driver.save_screenshot("phase1_failure_verification.png")
            print("📸 Phase 1 failure screenshot saved")
            return False
        
        # Step 6: Test Phase 2 - Comment input field detection
        print("\n🎯 STEP 6: TESTING PHASE 2 - Input Field Detection")
        print("-" * 50)
        
        # Check initial state
        print(f"Initial comment_field_detected: {comment_manager.comment_field_detected}")
        print(f"Initial comment_field_element: {comment_manager.comment_field_element}")
        
        # Execute Phase 2 - Find input field
        comment_field = comment_manager.find_comment_input_field()
        
        print(f"\nPhase 2 Result: {comment_field}")
        print(f"Comment field detected: {comment_manager.comment_field_detected}")
        print(f"Comment field element: {comment_manager.comment_field_element}")
        
        if comment_field:
            print("✅ PHASE 2 SUCCESS: Comment input field found!")
            
            # Get field details
            try:
                tag_name = comment_field.tag_name
                placeholder = comment_field.get_attribute('placeholder') or "No placeholder"
                class_name = comment_field.get_attribute('class') or "No class"
                
                print(f"📝 Field Details:")
                print(f"   Tag: {tag_name}")
                print(f"   Placeholder: {placeholder}")
                print(f"   Class: {class_name}")
                
            except Exception as e:
                print(f"⚠️ Could not get field details: {e}")
            
            # Take screenshot after Phase 2
            driver.save_screenshot("phase2_field_found.png")
            print("📸 Phase 2 screenshot saved: phase2_field_found.png")
            
        else:
            print("❌ PHASE 2 FAILED: Comment input field not found!")
            driver.save_screenshot("phase2_failure_verification.png")
            print("📸 Phase 2 failure screenshot saved")
            return False
        
        # Step 7: Test Phase 2 - Field activation
        print("\n🎯 STEP 7: TESTING PHASE 2 - Field Activation")
        print("-" * 50)
        
        activation_result = comment_manager.activate_comment_field(comment_field)
        
        print(f"Field activation result: {activation_result}")
        
        if activation_result:
            print("✅ PHASE 2 SUCCESS: Comment field activated!")
            
            # Take screenshot after activation
            driver.save_screenshot("phase2_field_activated.png")
            print("📸 Field activation screenshot saved: phase2_field_activated.png")
            
        else:
            print("❌ PHASE 2 FAILED: Field activation failed!")
            return False
        
        # Step 8: Test Phase 2 - Field validation
        print("\n🎯 STEP 8: TESTING PHASE 2 - Field Validation")
        print("-" * 50)
        
        validation_result = comment_manager.validate_comment_field_ready(comment_field)
        
        print(f"Field validation result: {validation_result}")
        
        if validation_result:
            print("✅ PHASE 2 SUCCESS: Comment field is ready for input!")
        else:
            print("⚠️ PHASE 2 WARNING: Field validation failed (may still work)")
        
        # Step 9: Final verification
        print("\n🔍 STEP 9: FINAL VERIFICATION")
        print("-" * 50)
        
        print("📊 FINAL STATUS:")
        print(f"   Phase 1 Navigation: {'✅ SUCCESS' if phase1_result else '❌ FAILED'}")
        print(f"   Phase 2 Detection: {'✅ SUCCESS' if comment_field else '❌ FAILED'}")
        print(f"   Phase 2 Activation: {'✅ SUCCESS' if activation_result else '❌ FAILED'}")
        print(f"   Phase 2 Validation: {'✅ SUCCESS' if validation_result else '⚠️ WARNING'}")
        
        print(f"\n📍 Current URL: {driver.current_url}")
        
        # Keep browser open for manual inspection
        print("\n⏳ MANUAL INSPECTION TIME:")
        print("Browser will stay open for 60 seconds for manual verification")
        print("Please check:")
        print("1. Are you on the Reddit comments page?")
        print("2. Is the comment input field visible?")
        print("3. Does the field have focus/cursor?")
        print("4. Can you see 'Join the conversation' placeholder?")
        
        time.sleep(60)
        
        # Final success check
        overall_success = phase1_result and comment_field and activation_result
        
        return overall_success
        
    except Exception as e:
        print(f"❌ CRITICAL ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        if driver:
            try:
                driver.quit()
                print("🧹 Browser closed successfully")
            except:
                pass

if __name__ == "__main__":
    print("🧪 STARTING COMPREHENSIVE PHASE 1 & 2 VERIFICATION")
    print("=" * 60)
    
    success = test_phase1_and_phase2()
    
    print("\n" + "=" * 60)
    print("📊 FINAL TEST RESULTS")
    print("=" * 60)
    
    if success:
        print("🎉 ALL TESTS PASSED!")
        print("✅ Phase 1: Comment Navigation - WORKING")
        print("✅ Phase 2: Input Field Detection - WORKING")
        print("✅ Phase 2: Field Activation - WORKING")
        print("🚀 Ready to proceed to Phase 3: Text Input")
    else:
        print("❌ SOME TESTS FAILED!")
        print("🔧 Check logs and screenshots for debugging")
        print("📸 Screenshots saved for analysis")
    
    print("\n" + "=" * 60)
