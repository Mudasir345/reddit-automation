"""
Phase 2 Issues Diagnostic Tool
Identifies potential issues beyond API problems
"""

import sys
import os
from datetime import datetime

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def diagnose_session_detection():
    """Diagnose session detection issues"""
    print("🔐 SESSION DETECTION DIAGNOSIS")
    print("=" * 50)
    
    try:
        from reddit_bot.accounts.account_manager import AccountManager
        
        account_manager = AccountManager()
        print("✅ AccountManager initialized")
        
        # Get combined status
        combined_accounts = account_manager.show_combined_status()
        print(f"✅ Combined accounts loaded: {len(combined_accounts) if combined_accounts else 0}")
        
        if combined_accounts:
            for i, account in enumerate(combined_accounts, 1):
                email = account.get('email', 'Unknown')
                print(f"\n👤 Account {i}: {email}")
                
                # Check individual session statuses
                gmail_status = account_manager.check_session_status(email)
                reddit_status = account_manager.check_reddit_session_status(email)
                
                print(f"   📧 Gmail Status: {gmail_status}")
                print(f"   🔴 Reddit Status: {reddit_status}")
                
                # Test new filtering logic
                gmail_logged_in = "Session exists" in str(gmail_status) or "Logged In" in str(gmail_status)
                reddit_logged_in = "Session exists" in str(reddit_status) or "Logged In" in str(reddit_status)
                
                both_logged_in = gmail_logged_in and reddit_logged_in
                
                print(f"   🔍 Gmail Detected: {gmail_logged_in}")
                print(f"   🔍 Reddit Detected: {reddit_logged_in}")
                print(f"   ✅ Both Sessions: {both_logged_in}")
                
                if both_logged_in:
                    print(f"   🎯 Account {i} should be available for Phase 2")
                else:
                    print(f"   ❌ Account {i} not ready for Phase 2")
        
        return True
        
    except Exception as e:
        print(f"❌ Session detection diagnosis failed: {e}")
        return False

def diagnose_browser_setup():
    """Diagnose browser setup issues"""
    print("\n🌐 BROWSER SETUP DIAGNOSIS")
    print("=" * 50)
    
    try:
        from reddit_bot.browser_setup.browser_config import BrowserConfigManager

        browser_manager = BrowserConfigManager()
        print("✅ BrowserConfigManager initialized")
        
        # Test browser setup
        print("🧪 Testing browser setup...")
        
        # Check if Chrome is available
        import subprocess
        try:
            result = subprocess.run(['chrome', '--version'], capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                print("✅ Chrome browser: Available")
            else:
                print("❌ Chrome browser: Not found")
        except:
            try:
                result = subprocess.run(['google-chrome', '--version'], capture_output=True, text=True, timeout=5)
                if result.returncode == 0:
                    print("✅ Chrome browser: Available (google-chrome)")
                else:
                    print("❌ Chrome browser: Not found")
            except:
                print("⚠️ Chrome browser: Cannot verify")
        
        # Check browser methods
        browser_methods = [
            'setup_browser',
            'get_chrome_options',
            'setup_chrome_driver'
        ]
        
        for method in browser_methods:
            if hasattr(browser_manager, method):
                print(f"✅ {method}: Available")
            else:
                print(f"❌ {method}: Missing")
        
        return True
        
    except Exception as e:
        print(f"❌ Browser setup diagnosis failed: {e}")
        return False

def diagnose_reddit_integration():
    """Diagnose Reddit integration issues"""
    print("\n🔴 REDDIT INTEGRATION DIAGNOSIS")
    print("=" * 50)
    
    try:
        from reddit_bot.phase2_activities.posting_activities import PostingActivities
        from reddit_bot.phase2_activities.commenting_activities import CommentingActivities
        
        # Test posting activities
        posting = PostingActivities()
        print("✅ PostingActivities initialized")
        
        # Test commenting activities
        commenting = CommentingActivities()
        print("✅ CommentingActivities initialized")
        
        # Check required methods
        posting_methods = [
            'execute_posting_session',
            'create_post',
            'log_activity_results'
        ]
        
        commenting_methods = [
            'execute_commenting_session',
            'create_comment',
            'find_posts_to_comment'
        ]
        
        print("\n📝 Posting Methods:")
        for method in posting_methods:
            if hasattr(posting, method):
                print(f"✅ {method}: Available")
            else:
                print(f"❌ {method}: Missing")
        
        print("\n💬 Commenting Methods:")
        for method in commenting_methods:
            if hasattr(commenting, method):
                print(f"✅ {method}: Available")
            else:
                print(f"❌ {method}: Missing")
        
        return True
        
    except Exception as e:
        print(f"❌ Reddit integration diagnosis failed: {e}")
        return False

def diagnose_content_generation():
    """Diagnose content generation beyond API"""
    print("\n📝 CONTENT GENERATION DIAGNOSIS")
    print("=" * 50)
    
    try:
        from reddit_bot.ai_content.content_generator import ContentGenerator
        from reddit_bot.ai_content.gpt_manager import GPTManager
        from reddit_bot.config.settings import Phase2Settings

        # Test content generator with proper gpt_manager
        gpt_manager = GPTManager()
        content_gen = ContentGenerator(gpt_manager)
        print("✅ ContentGenerator initialized")
        
        # Check settings
        settings_checks = [
            ('CONTENT_LENGTH_RANGE', Phase2Settings.CONTENT_LENGTH_RANGE),
            ('TARGET_SUBREDDITS', Phase2Settings.TARGET_SUBREDDITS),
            ('CONTENT_TYPES', Phase2Settings.CONTENT_TYPES)
        ]
        
        print("\n⚙️ Settings Check:")
        for setting_name, setting_value in settings_checks:
            print(f"✅ {setting_name}: {setting_value}")
        
        # Test content generation methods
        generation_methods = [
            'generate_post_content',
            'generate_comment_content',
            'generate_post_title'
        ]
        
        print("\n🎯 Generation Methods:")
        for method in generation_methods:
            if hasattr(content_gen, method):
                print(f"✅ {method}: Available")
            else:
                print(f"❌ {method}: Missing")
        
        return True
        
    except Exception as e:
        print(f"❌ Content generation diagnosis failed: {e}")
        return False

def diagnose_main_integration():
    """Diagnose main.py integration"""
    print("\n🎮 MAIN INTEGRATION DIAGNOSIS")
    print("=" * 50)
    
    try:
        from main import MainBotController
        
        controller = MainBotController()
        print("✅ MainBotController initialized")
        
        # Check Phase 2 integration
        if hasattr(controller, 'start_phase2_automation'):
            print("✅ start_phase2_automation: Available")
        else:
            print("❌ start_phase2_automation: Missing")
            return False
        
        # Check component integration
        components = [
            ('account_manager', 'Account Manager'),
            ('posting_activities', 'Posting Activities'),
            ('commenting_activities', 'Commenting Activities')
        ]
        
        for attr, name in components:
            if hasattr(controller, attr):
                print(f"✅ {name}: Integrated")
            else:
                print(f"❌ {name}: Not integrated")
        
        return True
        
    except Exception as e:
        print(f"❌ Main integration diagnosis failed: {e}")
        return False

def run_comprehensive_diagnosis():
    """Run comprehensive diagnosis"""
    print("🔍 COMPREHENSIVE PHASE 2 DIAGNOSIS")
    print("=" * 60)
    print(f"🕒 Diagnosis Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    diagnostic_tests = [
        ("Session Detection", diagnose_session_detection),
        ("Browser Setup", diagnose_browser_setup),
        ("Reddit Integration", diagnose_reddit_integration),
        ("Content Generation", diagnose_content_generation),
        ("Main Integration", diagnose_main_integration)
    ]
    
    results = {}
    
    for test_name, test_func in diagnostic_tests:
        try:
            result = test_func()
            results[test_name] = result
        except Exception as e:
            print(f"❌ {test_name} diagnosis crashed: {e}")
            results[test_name] = False
    
    # Summary
    print("\n📊 DIAGNOSIS SUMMARY")
    print("=" * 60)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name}")
        if result:
            passed += 1
    
    print(f"\n📈 Results: {passed}/{total} components working")
    
    # Recommendations
    print("\n💡 RECOMMENDATIONS:")
    print("=" * 60)
    
    if passed == total:
        print("🎉 ALL COMPONENTS WORKING!")
        print("✅ Phase 2 should work without issues")
        print("🚀 Proceed with confidence!")
    else:
        print("⚠️ SOME COMPONENTS HAVE ISSUES")
        failed_components = [name for name, result in results.items() if not result]
        print(f"❌ Failed components: {failed_components}")
        print("🔧 Fix these issues before Phase 2 testing")
    
    return passed == total

if __name__ == "__main__":
    success = run_comprehensive_diagnosis()
    
    if success:
        print("\n🚀 DIAGNOSIS: ALL CLEAR!")
        print("✅ Ready for Phase 2 testing")
    else:
        print("\n❌ DIAGNOSIS: ISSUES FOUND!")
        print("Please address the issues above")
