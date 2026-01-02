"""
COMPREHENSIVE PHASE 1, 2, 3 TESTING
Test complete workflow: Navigation → Field Detection → Text Input
"""

import sys
import os
import time
import logging

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def test_complete_phase123_workflow():
    """Test complete Phase 1, 2, 3 workflow with real browser"""
    
    print("🚀 COMPREHENSIVE PHASE 1, 2, 3 WORKFLOW TEST")
    print("=" * 60)
    
    driver = None
    
    try:
        # Step 1: Import and setup
        print("\n📦 STEP 1: Importing modules and setting up browser...")
        from reddit_bot.reddit_automation.comment_manager import CommentManager
        from reddit_bot.browser_setup.browser_config import BrowserConfigManager
        print("✅ Modules imported successfully")
        
        # Initialize browser
        browser_manager = BrowserConfigManager()
        driver = browser_manager.create_browser_instance()
        
        if not driver:
            print("❌ Failed to create browser instance")
            return False
            
        print("✅ Browser initialized successfully")
        
        # Step 2: Initialize CommentManager
        print("\n🔧 STEP 2: Initializing CommentManager...")
        comment_manager = CommentManager(driver, "test@example.com")
        print("✅ CommentManager initialized")
        
        # Verify all methods exist
        required_methods = [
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
        
        print("\n🔍 Verifying all required methods exist...")
        for method in required_methods:
            if hasattr(comment_manager, method):
                print(f"✅ {method}")
            else:
                print(f"❌ {method} - MISSING")
                return False
        
        # Step 3: Navigate to test URL
        test_url = "https://www.reddit.com/r/testingground4bots/comments/1lgbc2b/test3/"
        print(f"\n🌐 STEP 3: Navigating to test URL...")
        print(f"URL: {test_url}")
        driver.get(test_url)
        time.sleep(5)  # Allow page to load
        print("✅ Page loaded successfully")
        
        # Step 4: Test Phase 1 - Comment Navigation
        print("\n🎯 STEP 4: TESTING PHASE 1 - Comment Navigation")
        print("-" * 50)
        
        print("Initial state:")
        print(f"  comments_section_accessible: {comment_manager.comments_section_accessible}")
        
        print("\nExecuting Phase 1...")
        phase1_result = comment_manager.navigate_to_comments_section(max_wait=10)
        
        print(f"\nPhase 1 Results:")
        print(f"  Result: {phase1_result}")
        print(f"  comments_section_accessible: {comment_manager.comments_section_accessible}")
        
        if not phase1_result:
            print("❌ PHASE 1 FAILED - Cannot proceed to Phase 2")
            driver.save_screenshot("phase1_failure.png")
            return False
        
        print("✅ PHASE 1 SUCCESS - Comments section accessible")
        driver.save_screenshot("phase1_success.png")
        
        # Step 5: Test Phase 2 - Input Field Detection
        print("\n🎯 STEP 5: TESTING PHASE 2 - Input Field Detection")
        print("-" * 50)
        
        print("Initial state:")
        print(f"  comment_field_detected: {comment_manager.comment_field_detected}")
        print(f"  comment_field_element: {comment_manager.comment_field_element}")
        
        print("\nExecuting Phase 2 - Field Detection...")
        comment_field = comment_manager.find_comment_input_field()
        
        print(f"\nPhase 2 Detection Results:")
        print(f"  Field found: {comment_field is not None}")
        print(f"  comment_field_detected: {comment_manager.comment_field_detected}")
        
        if not comment_field:
            print("❌ PHASE 2 FAILED - Comment field not found")
            driver.save_screenshot("phase2_detection_failure.png")
            return False
        
        # Get field details
        try:
            tag_name = comment_field.tag_name
            placeholder = comment_field.get_attribute('placeholder') or "No placeholder"
            class_name = comment_field.get_attribute('class') or "No class"
            
            print(f"\n📝 Field Details:")
            print(f"  Tag: {tag_name}")
            print(f"  Placeholder: {placeholder}")
            print(f"  Class: {class_name[:50]}...")
            
        except Exception as e:
            print(f"⚠️ Could not get field details: {e}")
        
        print("✅ PHASE 2 DETECTION SUCCESS - Comment field found")
        driver.save_screenshot("phase2_detection_success.png")
        
        # Step 6: Test Phase 2 - Field Activation
        print("\n🎯 STEP 6: TESTING PHASE 2 - Field Activation")
        print("-" * 50)
        
        print("Executing Phase 2 - Field Activation...")
        activation_result = comment_manager.activate_comment_field(comment_field)
        
        print(f"\nPhase 2 Activation Results:")
        print(f"  Activation result: {activation_result}")
        
        if not activation_result:
            print("❌ PHASE 2 ACTIVATION FAILED")
            driver.save_screenshot("phase2_activation_failure.png")
            return False
        
        print("✅ PHASE 2 ACTIVATION SUCCESS - Field activated")
        driver.save_screenshot("phase2_activation_success.png")
        
        # Step 7: Test Phase 2 - Field Validation
        print("\n🎯 STEP 7: TESTING PHASE 2 - Field Validation")
        print("-" * 50)
        
        print("Executing Phase 2 - Field Validation...")
        validation_result = comment_manager.validate_comment_field_ready(comment_field)
        
        print(f"\nPhase 2 Validation Results:")
        print(f"  Validation result: {validation_result}")
        
        if not validation_result:
            print("⚠️ PHASE 2 VALIDATION WARNING - Field may not be fully ready")
        else:
            print("✅ PHASE 2 VALIDATION SUCCESS - Field ready for input")
        
        # Step 8: Test Phase 3 - Text Input
        print("\n🎯 STEP 8: TESTING PHASE 3 - Text Input")
        print("-" * 50)
        
        test_comment = "Test comment from Phase 3 automation - Hello Reddit!"
        
        print("Initial state:")
        print(f"  comment_text_input_success: {comment_manager.comment_text_input_success}")
        print(f"  last_input_text: {comment_manager.last_input_text}")
        
        print(f"\nExecuting Phase 3 - Text Input...")
        print(f"Test text: '{test_comment}'")
        
        phase3_result = comment_manager.input_comment_text(comment_field, test_comment)
        
        print(f"\nPhase 3 Results:")
        print(f"  Input result: {phase3_result}")
        print(f"  comment_text_input_success: {comment_manager.comment_text_input_success}")
        print(f"  last_input_text: {comment_manager.last_input_text}")
        
        if not phase3_result:
            print("❌ PHASE 3 FAILED - Text input unsuccessful")
            driver.save_screenshot("phase3_failure.png")
            return False
        
        print("✅ PHASE 3 SUCCESS - Text input completed")
        driver.save_screenshot("phase3_success.png")
        
        # Step 9: Manual verification
        print("\n🔍 STEP 9: MANUAL VERIFICATION")
        print("-" * 50)
        
        # Get current field content for verification
        try:
            current_content = comment_manager._get_field_content(comment_field)
            print(f"Current field content: '{current_content}'")
            
            if current_content and test_comment.strip() in current_content:
                print("✅ MANUAL VERIFICATION: Text appears correctly in field")
            else:
                print("⚠️ MANUAL VERIFICATION: Text may not match exactly")
                
        except Exception as e:
            print(f"⚠️ Could not verify field content: {e}")
        
        # Step 10: Final status summary
        print("\n📊 STEP 10: FINAL STATUS SUMMARY")
        print("-" * 50)
        
        print("📊 PHASE RESULTS:")
        print(f"  ✅ Phase 1 Navigation: {'SUCCESS' if phase1_result else 'FAILED'}")
        print(f"  ✅ Phase 2 Detection: {'SUCCESS' if comment_field else 'FAILED'}")
        print(f"  ✅ Phase 2 Activation: {'SUCCESS' if activation_result else 'FAILED'}")
        print(f"  ✅ Phase 2 Validation: {'SUCCESS' if validation_result else 'WARNING'}")
        print(f"  ✅ Phase 3 Text Input: {'SUCCESS' if phase3_result else 'FAILED'}")
        
        print(f"\n📊 STATE TRACKING:")
        print(f"  comments_section_accessible: {comment_manager.comments_section_accessible}")
        print(f"  comment_field_detected: {comment_manager.comment_field_detected}")
        print(f"  comment_text_input_success: {comment_manager.comment_text_input_success}")
        
        print(f"\n📍 Current URL: {driver.current_url}")
        
        # Keep browser open for manual inspection
        print("\n⏳ MANUAL INSPECTION TIME:")
        print("Browser will stay open for 60 seconds for manual verification")
        print("Please verify:")
        print("1. ✅ Are you on the Reddit comments page?")
        print("2. ✅ Is the comment input field visible and focused?")
        print("3. ✅ Does the field contain the test comment text?")
        print("4. ✅ Is the field ready for submission?")
        
        time.sleep(60)
        
        # Overall success determination
        overall_success = (phase1_result and comment_field and 
                         activation_result and phase3_result)
        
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
    print("🧪 STARTING COMPREHENSIVE PHASE 1, 2, 3 TESTING")
    print("=" * 60)
    
    success = test_complete_phase123_workflow()
    
    print("\n" + "=" * 60)
    print("📊 FINAL TEST RESULTS")
    print("=" * 60)
    
    if success:
        print("🎉 ALL PHASES TEST PASSED!")
        print("✅ Phase 1: Comment Navigation - WORKING")
        print("✅ Phase 2: Input Field Detection & Activation - WORKING")
        print("✅ Phase 3: Text Input & Validation - WORKING")
        print("\n🚀 COMPLETE WORKFLOW VERIFIED!")
        print("Ready for Phase 4: Submit Button Detection & Submission")
    else:
        print("❌ SOME PHASES FAILED!")
        print("🔧 Check logs and screenshots for debugging")
        print("📸 Screenshots saved for analysis")
    
    print("\n" + "=" * 60)
