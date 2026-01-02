"""
Test Phase 1 imports and basic functionality
"""

import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test if all required imports work"""
    print("🔍 Testing Phase 1 imports...")
    
    try:
        # Test basic imports
        print("📦 Testing basic imports...")
        import sys
        import os
        import time
        import logging
        print("✅ Basic imports successful")
        
        # Test reddit_bot imports
        print("📦 Testing reddit_bot imports...")
        from reddit_bot.reddit_automation.comment_manager import CommentManager
        print("✅ CommentManager import successful")
        
        # Test if new methods exist
        print("🔍 Checking new Phase 1 methods...")
        
        # Create a mock driver for testing
        class MockDriver:
            def get(self, url): pass
            def get_window_size(self): return {'width': 1920, 'height': 1080}
            def find_element(self, by, value): pass
            def find_elements(self, by, value): return []
            def save_screenshot(self, filename): pass
            def quit(self): pass
        
        mock_driver = MockDriver()
        comment_manager = CommentManager(mock_driver, "test@example.com")
        
        # Check if Phase 1 methods exist
        phase1_methods = [
            'navigate_to_comments_section',
            'find_comments_navigation_element', 
            'verify_comments_section_loaded'
        ]
        
        for method in phase1_methods:
            if hasattr(comment_manager, method):
                print(f"✅ Method {method} exists")
            else:
                print(f"❌ Method {method} missing")
                return False
        
        # Check if new attribute exists
        if hasattr(comment_manager, 'comments_section_accessible'):
            print("✅ Attribute comments_section_accessible exists")
        else:
            print("❌ Attribute comments_section_accessible missing")
            return False
        
        print("✅ All Phase 1 imports and methods verified!")
        return True
        
    except Exception as e:
        print(f"❌ Import test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_method_signatures():
    """Test method signatures"""
    print("\n🔍 Testing Phase 1 method signatures...")
    
    try:
        from reddit_bot.reddit_automation.comment_manager import CommentManager
        import inspect
        
        # Create mock instance
        class MockDriver:
            def get(self, url): pass
            def get_window_size(self): return {'width': 1920, 'height': 1080}
        
        mock_driver = MockDriver()
        comment_manager = CommentManager(mock_driver, "test@example.com")
        
        # Check navigate_to_comments_section signature
        method = getattr(comment_manager, 'navigate_to_comments_section')
        sig = inspect.signature(method)
        print(f"✅ navigate_to_comments_section signature: {sig}")
        
        # Check find_comments_navigation_element signature  
        method = getattr(comment_manager, 'find_comments_navigation_element')
        sig = inspect.signature(method)
        print(f"✅ find_comments_navigation_element signature: {sig}")
        
        # Check verify_comments_section_loaded signature
        method = getattr(comment_manager, 'verify_comments_section_loaded')
        sig = inspect.signature(method)
        print(f"✅ verify_comments_section_loaded signature: {sig}")
        
        print("✅ All method signatures verified!")
        return True
        
    except Exception as e:
        print(f"❌ Method signature test failed: {str(e)}")
        return False

if __name__ == "__main__":
    print("🧪 PHASE 1 IMPORT AND STRUCTURE TEST")
    print("=" * 50)
    
    # Test imports first
    if test_imports():
        print("\n" + "=" * 50)
        
        # Test method signatures
        if test_method_signatures():
            print("\n✅ ALL PHASE 1 STRUCTURE TESTS PASSED!")
            print("🚀 Phase 1 implementation is ready for browser testing")
        else:
            print("\n❌ METHOD SIGNATURE TESTS FAILED!")
    else:
        print("\n❌ IMPORT TESTS FAILED!")
        print("🔧 Check Phase 1 implementation in comment_manager.py")
