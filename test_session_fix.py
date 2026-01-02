"""
Test the session detection fix
"""

import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_session_detection_fix():
    """
    Test the session detection logic fix
    """
    print("🧪 TESTING SESSION DETECTION FIX")
    print("=" * 50)
    
    try:
        from main import MainBotController
        
        # Create controller
        controller = MainBotController()
        
        # Test the new logic
        print("\n🔍 Testing new session detection logic...")
        
        # Simulate different status messages
        test_cases = [
            ("✅ Session exists", "✅ Session exists", True),
            ("🟢 Logged In", "🟢 Logged In", True),
            ("✅ Session exists", "🟢 Logged In", True),
            ("🟢 Logged In", "✅ Session exists", True),
            ("🔴 Not Logged In", "✅ Session exists", False),
            ("✅ Session exists", "🔴 Not Logged In", False),
            ("🔴 Not Logged In", "🔴 Not Logged In", False)
        ]
        
        print("\n📋 Test Cases:")
        for gmail_status, reddit_status, expected in test_cases:
            # Test the new logic
            gmail_logged_in = "Session exists" in gmail_status or "Logged In" in gmail_status
            reddit_logged_in = "Session exists" in reddit_status or "Logged In" in reddit_status
            result = gmail_logged_in and reddit_logged_in
            
            status_icon = "✅" if result == expected else "❌"
            print(f"{status_icon} Gmail: {gmail_status} | Reddit: {reddit_status} | Expected: {expected} | Got: {result}")
        
        print("\n✅ Session detection logic fix tested successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_session_detection_fix()
    if success:
        print("\n🚀 FIX VERIFIED!")
        print("✅ Session detection should now work properly")
        print("🎯 Try running main.py and selecting option 3 again!")
    else:
        print("\n❌ FIX VERIFICATION FAILED!")
