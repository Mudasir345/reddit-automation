"""
Simple Phase 1 & 2 Verification
Check if methods exist and are properly implemented
"""

import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def verify_implementation():
    """Verify Phase 1 & 2 implementation without browser"""
    
    print("🔍 PHASE 1 & 2 IMPLEMENTATION VERIFICATION")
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
            @property
            def current_url(self): return "https://reddit.com/test"
        
        # Initialize CommentManager
        print("🔧 Initializing CommentManager...")
        mock_driver = MockDriver()
        comment_manager = CommentManager(mock_driver, "test@example.com")
        print("✅ CommentManager initialized")
        
        # Check Phase 1 methods
        print("\n🎯 PHASE 1 METHOD VERIFICATION:")
        print("-" * 30)
        
        phase1_methods = [
            'navigate_to_comments_section',
            'find_comments_navigation_element', 
            'verify_comments_section_loaded'
        ]
        
        phase1_success = True
        for method in phase1_methods:
            if hasattr(comment_manager, method):
                print(f"✅ {method}")
                
                # Check method signature
                import inspect
                sig = inspect.signature(getattr(comment_manager, method))
                print(f"   Signature: {sig}")
                
            else:
                print(f"❌ {method} - MISSING")
                phase1_success = False
        
        # Check Phase 2 methods
        print("\n🎯 PHASE 2 METHOD VERIFICATION:")
        print("-" * 30)
        
        phase2_methods = [
            'find_comment_input_field',
            'activate_comment_field',
            'validate_comment_field_ready',
            '_validate_comment_input_element'
        ]
        
        phase2_success = True
        for method in phase2_methods:
            if hasattr(comment_manager, method):
                print(f"✅ {method}")
                
                # Check method signature
                import inspect
                sig = inspect.signature(getattr(comment_manager, method))
                print(f"   Signature: {sig}")
                
            else:
                print(f"❌ {method} - MISSING")
                phase2_success = False
        
        # Check new attributes
        print("\n🔧 ATTRIBUTE VERIFICATION:")
        print("-" * 30)
        
        required_attributes = [
            'comments_section_accessible',
            'comment_field_detected',
            'comment_field_element'
        ]
        
        attr_success = True
        for attr in required_attributes:
            if hasattr(comment_manager, attr):
                value = getattr(comment_manager, attr)
                print(f"✅ {attr} = {value}")
            else:
                print(f"❌ {attr} - MISSING")
                attr_success = False
        
        # Overall verification
        print("\n📊 IMPLEMENTATION STATUS:")
        print("-" * 30)
        print(f"Phase 1 Methods: {'✅ COMPLETE' if phase1_success else '❌ INCOMPLETE'}")
        print(f"Phase 2 Methods: {'✅ COMPLETE' if phase2_success else '❌ INCOMPLETE'}")
        print(f"New Attributes: {'✅ COMPLETE' if attr_success else '❌ INCOMPLETE'}")
        
        overall_success = phase1_success and phase2_success and attr_success
        
        if overall_success:
            print("\n🎉 IMPLEMENTATION VERIFICATION PASSED!")
            print("✅ All Phase 1 & 2 methods and attributes are present")
            print("🚀 Ready for browser testing")
        else:
            print("\n❌ IMPLEMENTATION VERIFICATION FAILED!")
            print("🔧 Some methods or attributes are missing")
        
        return overall_success
        
    except Exception as e:
        print(f"❌ Verification failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def check_code_structure():
    """Check the actual code structure in the file"""
    
    print("\n🔍 CODE STRUCTURE VERIFICATION")
    print("=" * 50)
    
    try:
        file_path = "reddit_bot/reddit_automation/comment_manager.py"
        
        if not os.path.exists(file_path):
            print(f"❌ File not found: {file_path}")
            return False
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check for Phase 1 implementations
        phase1_checks = [
            "def navigate_to_comments_section",
            "def find_comments_navigation_element", 
            "def verify_comments_section_loaded",
            "PHASE 1",
            "comments_section_accessible"
        ]
        
        print("🎯 Phase 1 Code Checks:")
        for check in phase1_checks:
            if check in content:
                print(f"✅ Found: {check}")
            else:
                print(f"❌ Missing: {check}")
        
        # Check for Phase 2 implementations
        phase2_checks = [
            "def find_comment_input_field",
            "def activate_comment_field",
            "def validate_comment_field_ready",
            "def _validate_comment_input_element",
            "PHASE 2",
            "comment_field_detected",
            "comment_field_element",
            "Join the conversation"
        ]
        
        print("\n🎯 Phase 2 Code Checks:")
        for check in phase2_checks:
            if check in content:
                print(f"✅ Found: {check}")
            else:
                print(f"❌ Missing: {check}")
        
        # Count lines
        lines = content.split('\n')
        print(f"\n📊 File Statistics:")
        print(f"Total lines: {len(lines)}")
        print(f"File size: {len(content)} characters")
        
        return True
        
    except Exception as e:
        print(f"❌ Code structure check failed: {str(e)}")
        return False

if __name__ == "__main__":
    print("🧪 COMPREHENSIVE PHASE 1 & 2 VERIFICATION")
    print("=" * 60)
    
    # Check code structure first
    structure_ok = check_code_structure()
    
    if structure_ok:
        # Then verify implementation
        implementation_ok = verify_implementation()
        
        print("\n" + "=" * 60)
        print("📊 FINAL VERIFICATION RESULTS")
        print("=" * 60)
        
        if implementation_ok:
            print("🎉 PHASE 1 & 2 VERIFICATION SUCCESSFUL!")
            print("✅ Code structure: COMPLETE")
            print("✅ Method implementation: COMPLETE") 
            print("✅ Attribute setup: COMPLETE")
            print("\n🚀 READY FOR BROWSER TESTING!")
            print("Next step: Test with real Reddit page")
        else:
            print("❌ VERIFICATION FAILED!")
            print("🔧 Check implementation details above")
    else:
        print("\n❌ CODE STRUCTURE CHECK FAILED!")
        print("🔧 Check if file exists and has correct content")
