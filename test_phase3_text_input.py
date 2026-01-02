"""
PHASE 3 TEST: Comment Text Input and Validation
Test the input_comment_text functionality and validation
"""

import sys
import os
import logging

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def test_phase3_implementation():
    """Test Phase 3 implementation without browser"""
    
    print("🔍 PHASE 3 IMPLEMENTATION VERIFICATION")
    print("=" * 50)
    
    try:
        # Test imports
        print("📦 Testing imports...")
        from reddit_bot.reddit_automation.comment_manager import CommentManager
        print("✅ CommentManager imported successfully")
        
        # Create mock driver for testing
        class MockDriver:
            def get(self, url): pass
            def get_window_size(self): return {'width': 1920, 'height': 1080}
            def find_element(self, by, value): pass
            def find_elements(self, by, value): return []
            def save_screenshot(self, filename): pass
            def quit(self): pass
            def execute_script(self, script, *args): return ""
            @property
            def current_url(self): return "https://reddit.com/test"
        
        # Initialize CommentManager
        print("🔧 Initializing CommentManager...")
        mock_driver = MockDriver()
        comment_manager = CommentManager(mock_driver, "test@example.com")
        print("✅ CommentManager initialized")
        
        # Check Phase 3 methods
        print("\n🎯 PHASE 3 METHOD VERIFICATION:")
        print("-" * 30)
        
        phase3_methods = [
            'input_comment_text',
            'validate_text_input',
            'clear_and_retry_input',
            '_input_with_human_typing',
            '_input_with_send_keys',
            '_input_with_javascript',
            '_input_with_clear_retry',
            '_get_field_content'
        ]
        
        phase3_success = True
        for method in phase3_methods:
            if hasattr(comment_manager, method):
                print(f"✅ {method}")
                
                # Check method signature
                import inspect
                sig = inspect.signature(getattr(comment_manager, method))
                print(f"   Signature: {sig}")
                
            else:
                print(f"❌ {method} - MISSING")
                phase3_success = False
        
        # Check new Phase 3 attributes
        print("\n🔧 PHASE 3 ATTRIBUTE VERIFICATION:")
        print("-" * 30)
        
        phase3_attributes = [
            'comment_text_input_success',
            'last_input_text'
        ]
        
        attr_success = True
        for attr in phase3_attributes:
            if hasattr(comment_manager, attr):
                value = getattr(comment_manager, attr)
                print(f"✅ {attr} = {value}")
            else:
                print(f"❌ {attr} - MISSING")
                attr_success = False
        
        # Overall verification
        print("\n📊 PHASE 3 IMPLEMENTATION STATUS:")
        print("-" * 30)
        print(f"Phase 3 Methods: {'✅ COMPLETE' if phase3_success else '❌ INCOMPLETE'}")
        print(f"Phase 3 Attributes: {'✅ COMPLETE' if attr_success else '❌ INCOMPLETE'}")
        
        overall_success = phase3_success and attr_success
        
        if overall_success:
            print("\n🎉 PHASE 3 IMPLEMENTATION VERIFICATION PASSED!")
            print("✅ All Phase 3 methods and attributes are present")
            print("🚀 Ready for browser testing")
        else:
            print("\n❌ PHASE 3 IMPLEMENTATION VERIFICATION FAILED!")
            print("🔧 Some methods or attributes are missing")
        
        return overall_success
        
    except Exception as e:
        print(f"❌ Verification failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def check_phase3_code_structure():
    """Check Phase 3 code structure in the file"""
    
    print("\n🔍 PHASE 3 CODE STRUCTURE VERIFICATION")
    print("=" * 50)
    
    try:
        file_path = "reddit_bot/reddit_automation/comment_manager.py"
        
        if not os.path.exists(file_path):
            print(f"❌ File not found: {file_path}")
            return False
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check for Phase 3 implementations
        phase3_checks = [
            "def input_comment_text",
            "def validate_text_input",
            "def clear_and_retry_input",
            "def _input_with_human_typing",
            "def _input_with_send_keys", 
            "def _input_with_javascript",
            "def _input_with_clear_retry",
            "def _get_field_content",
            "PHASE 3",
            "comment_text_input_success",
            "last_input_text",
            "human_typing",
            "send_keys",
            "javascript",
            "clear_retry"
        ]
        
        print("🎯 Phase 3 Code Checks:")
        missing_items = []
        for check in phase3_checks:
            if check in content:
                print(f"✅ Found: {check}")
            else:
                print(f"❌ Missing: {check}")
                missing_items.append(check)
        
        # Count Phase 3 specific content
        phase3_count = content.count("PHASE 3")
        print(f"\n📊 Phase 3 Statistics:")
        print(f"'PHASE 3' mentions: {phase3_count}")
        print(f"Missing items: {len(missing_items)}")
        
        if missing_items:
            print(f"❌ Missing items: {missing_items}")
            return False
        else:
            print("✅ All Phase 3 code elements found")
            return True
        
    except Exception as e:
        print(f"❌ Code structure check failed: {str(e)}")
        return False

def verify_all_phases():
    """Verify all phases (1, 2, 3) are properly implemented"""
    
    print("\n🔍 ALL PHASES COMPREHENSIVE VERIFICATION")
    print("=" * 50)
    
    try:
        from reddit_bot.reddit_automation.comment_manager import CommentManager
        
        # Create mock instance
        class MockDriver:
            def get(self, url): pass
            def execute_script(self, script, *args): return ""
        
        mock_driver = MockDriver()
        comment_manager = CommentManager(mock_driver, "test@example.com")
        
        # Check all phase methods
        all_methods = {
            "Phase 1": [
                'navigate_to_comments_section',
                'find_comments_navigation_element', 
                'verify_comments_section_loaded'
            ],
            "Phase 2": [
                'find_comment_input_field',
                'activate_comment_field',
                'validate_comment_field_ready'
            ],
            "Phase 3": [
                'input_comment_text',
                'validate_text_input',
                'clear_and_retry_input'
            ]
        }
        
        all_attributes = {
            "Phase 1": ['comments_section_accessible'],
            "Phase 2": ['comment_field_detected', 'comment_field_element'],
            "Phase 3": ['comment_text_input_success', 'last_input_text']
        }
        
        print("🎯 ALL PHASES METHOD VERIFICATION:")
        print("-" * 40)
        
        overall_success = True
        
        for phase, methods in all_methods.items():
            print(f"\n{phase} Methods:")
            for method in methods:
                if hasattr(comment_manager, method):
                    print(f"  ✅ {method}")
                else:
                    print(f"  ❌ {method} - MISSING")
                    overall_success = False
        
        print("\n🔧 ALL PHASES ATTRIBUTE VERIFICATION:")
        print("-" * 40)
        
        for phase, attributes in all_attributes.items():
            print(f"\n{phase} Attributes:")
            for attr in attributes:
                if hasattr(comment_manager, attr):
                    print(f"  ✅ {attr}")
                else:
                    print(f"  ❌ {attr} - MISSING")
                    overall_success = False
        
        print(f"\n📊 OVERALL STATUS: {'✅ ALL PHASES COMPLETE' if overall_success else '❌ SOME PHASES INCOMPLETE'}")
        
        return overall_success
        
    except Exception as e:
        print(f"❌ All phases verification failed: {str(e)}")
        return False

if __name__ == "__main__":
    print("🧪 COMPREHENSIVE PHASE 3 VERIFICATION")
    print("=" * 60)
    
    # Check Phase 3 code structure first
    structure_ok = check_phase3_code_structure()
    
    if structure_ok:
        # Then verify Phase 3 implementation
        implementation_ok = test_phase3_implementation()
        
        if implementation_ok:
            # Finally verify all phases together
            all_phases_ok = verify_all_phases()
            
            print("\n" + "=" * 60)
            print("📊 FINAL VERIFICATION RESULTS")
            print("=" * 60)
            
            if all_phases_ok:
                print("🎉 ALL PHASES VERIFICATION SUCCESSFUL!")
                print("✅ Phase 1: Comment Navigation - COMPLETE")
                print("✅ Phase 2: Input Field Detection - COMPLETE") 
                print("✅ Phase 3: Text Input & Validation - COMPLETE")
                print("\n🚀 READY FOR COMPREHENSIVE BROWSER TESTING!")
                print("Next step: Test complete workflow with real Reddit page")
            else:
                print("❌ SOME PHASES VERIFICATION FAILED!")
                print("🔧 Check implementation details above")
        else:
            print("\n❌ PHASE 3 IMPLEMENTATION VERIFICATION FAILED!")
    else:
        print("\n❌ PHASE 3 CODE STRUCTURE CHECK FAILED!")
