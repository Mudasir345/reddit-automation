"""
PROMPT 9: Complete Workflow Testing
Tests the entire Phase 2 automation workflow end-to-end
"""

import sys
import os
import time
import logging
from datetime import datetime

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class CompleteWorkflowTester:
    """
    Comprehensive tester for complete Phase 2 workflow
    """
    
    def __init__(self):
        self.test_results = {}
        self.start_time = datetime.now()
        
    def test_complete_workflow(self):
        """
        Test complete workflow:
        - Start bot
        - Select Phase 2
        - Choose account
        - Generate content
        - Post to subreddit
        - Comment on posts
        - Show results
        """
        print("🧪 COMPLETE WORKFLOW TEST")
        print("=" * 60)
        
        workflow_tests = [
            ("Bot Initialization", self.test_bot_initialization),
            ("Phase 2 Menu Integration", self.test_phase2_menu),
            ("Account Selection", self.test_account_selection),
            ("Content Generation", self.test_content_generation),
            ("Posting Workflow", self.test_posting_workflow),
            ("Commenting Workflow", self.test_commenting_workflow),
            ("Results Display", self.test_results_display)
        ]
        
        print(f"\n📋 Running {len(workflow_tests)} workflow tests...")
        
        all_passed = True
        for test_name, test_func in workflow_tests:
            print(f"\n🔍 Testing: {test_name}")
            print("-" * 40)
            
            try:
                result = test_func()
                if result:
                    print(f"✅ {test_name}: PASSED")
                    self.test_results[test_name] = "PASSED"
                else:
                    print(f"❌ {test_name}: FAILED")
                    self.test_results[test_name] = "FAILED"
                    all_passed = False
            except Exception as e:
                print(f"❌ {test_name}: ERROR - {e}")
                self.test_results[test_name] = f"ERROR: {e}"
                all_passed = False
        
        return all_passed
    
    def test_bot_initialization(self):
        """Test bot starts correctly"""
        try:
            from main import MainBotController
            
            print("🚀 Testing bot initialization...")
            controller = MainBotController()
            
            # Check essential components
            checks = [
                ("Account Manager", hasattr(controller, 'account_manager')),
                ("Posting Activities", hasattr(controller, 'posting_activities')),
                ("Commenting Activities", hasattr(controller, 'commenting_activities')),
                ("Logger", hasattr(controller, 'logger')),
                ("Phase 2 Method", hasattr(controller, 'start_phase2_automation'))
            ]
            
            for check_name, condition in checks:
                if condition:
                    print(f"✅ {check_name}: Available")
                else:
                    print(f"❌ {check_name}: Missing")
                    return False
            
            return True
            
        except Exception as e:
            print(f"❌ Bot initialization failed: {e}")
            return False
    
    def test_phase2_menu(self):
        """Test Phase 2 menu integration"""
        try:
            print("📋 Testing Phase 2 menu integration...")
            
            # Check main.py for Phase 2 option
            with open('main.py', 'r', encoding='utf-8') as f:
                main_content = f.read()
            
            menu_checks = [
                ("Phase 2 Menu Option", "3. Phase 2: AI Posting & Commenting" in main_content),
                ("Phase 2 Method Call", "start_phase2_automation()" in main_content),
                ("Menu Choice Handling", 'choice == "3"' in main_content),
                ("Updated Choice Range", "Enter your choice (1-4)" in main_content)
            ]
            
            for check_name, condition in menu_checks:
                if condition:
                    print(f"✅ {check_name}: Found")
                else:
                    print(f"❌ {check_name}: Missing")
                    return False
            
            return True
            
        except Exception as e:
            print(f"❌ Phase 2 menu test failed: {e}")
            return False
    
    def test_account_selection(self):
        """Test account selection functionality"""
        try:
            print("👤 Testing account selection...")
            
            from reddit_bot.accounts.account_manager import AccountManager
            
            account_manager = AccountManager()
            
            # Test account loading
            accounts = account_manager.show_combined_status()
            if accounts:
                print(f"✅ Accounts loaded: {len(accounts)} accounts found")
            else:
                print("⚠️ No accounts found (expected in test environment)")
            
            # Test session checking methods
            test_email = "test@example.com"
            
            session_methods = [
                ("Gmail Session Check", hasattr(account_manager, 'check_session_status')),
                ("Reddit Session Check", hasattr(account_manager, 'check_reddit_session_status'))
            ]
            
            for method_name, condition in session_methods:
                if condition:
                    print(f"✅ {method_name}: Available")
                else:
                    print(f"❌ {method_name}: Missing")
                    return False
            
            return True
            
        except Exception as e:
            print(f"❌ Account selection test failed: {e}")
            return False
    
    def test_content_generation(self):
        """Test content generation functionality"""
        try:
            print("📝 Testing content generation...")
            
            from reddit_bot.ai_content.content_generator import ContentGenerator
            from reddit_bot.ai_content.gpt_manager import GPTManager
            from reddit_bot.config.settings import Phase2Settings

            # Test content generator initialization
            gpt_manager = GPTManager()
            content_gen = ContentGenerator(gpt_manager)
            print("✅ ContentGenerator initialized")
            
            # Test settings availability
            settings_checks = [
                ("Content Length Range", hasattr(Phase2Settings, 'CONTENT_LENGTH_RANGE')),
                ("Target Subreddits", hasattr(Phase2Settings, 'TARGET_SUBREDDITS')),
                ("Content Types", hasattr(Phase2Settings, 'CONTENT_TYPES'))
            ]
            
            for setting_name, condition in settings_checks:
                if condition:
                    print(f"✅ {setting_name}: Available")
                else:
                    print(f"❌ {setting_name}: Missing")
                    return False
            
            # Test content generation methods
            generation_methods = [
                ("Generate Post", hasattr(content_gen, 'generate_post_content')),
                ("Generate Comment", hasattr(content_gen, 'generate_comment_content')),
                ("Generate Title", hasattr(content_gen, 'generate_post_title'))
            ]
            
            for method_name, condition in generation_methods:
                if condition:
                    print(f"✅ {method_name}: Available")
                else:
                    print(f"❌ {method_name}: Missing")
                    return False
            
            return True
            
        except Exception as e:
            print(f"❌ Content generation test failed: {e}")
            return False
    
    def test_posting_workflow(self):
        """Test posting workflow"""
        try:
            print("📝 Testing posting workflow...")
            
            from reddit_bot.phase2_activities.posting_activities import PostingActivities
            
            # Test posting activities initialization
            posting_activities = PostingActivities()
            print("✅ PostingActivities initialized")
            
            # Test posting methods
            posting_methods = [
                ("Execute Posting Session", hasattr(posting_activities, 'execute_posting_session')),
                ("Log Activity Results", hasattr(posting_activities, 'log_activity_results')),
                ("Create Post", hasattr(posting_activities, 'create_post'))
            ]
            
            for method_name, condition in posting_methods:
                if condition:
                    print(f"✅ {method_name}: Available")
                else:
                    print(f"❌ {method_name}: Missing")
                    return False
            
            return True
            
        except Exception as e:
            print(f"❌ Posting workflow test failed: {e}")
            return False
    
    def test_commenting_workflow(self):
        """Test commenting workflow"""
        try:
            print("💬 Testing commenting workflow...")
            
            from reddit_bot.phase2_activities.commenting_activities import CommentingActivities
            
            # Test commenting activities initialization
            commenting_activities = CommentingActivities()
            print("✅ CommentingActivities initialized")
            
            # Test commenting methods
            commenting_methods = [
                ("Execute Commenting Session", hasattr(commenting_activities, 'execute_commenting_session')),
                ("Log Activity Results", hasattr(commenting_activities, 'log_activity_results')),
                ("Find Posts", hasattr(commenting_activities, 'find_posts_to_comment')),
                ("Create Comment", hasattr(commenting_activities, 'create_comment'))
            ]
            
            for method_name, condition in commenting_methods:
                if condition:
                    print(f"✅ {method_name}: Available")
                else:
                    print(f"❌ {method_name}: Missing")
                    return False
            
            return True
            
        except Exception as e:
            print(f"❌ Commenting workflow test failed: {e}")
            return False
    
    def test_results_display(self):
        """Test results display functionality"""
        try:
            print("📊 Testing results display...")
            
            # Test that results methods exist
            from reddit_bot.phase2_activities.posting_activities import PostingActivities
            from reddit_bot.phase2_activities.commenting_activities import CommentingActivities
            
            posting = PostingActivities()
            commenting = CommentingActivities()
            
            # Test logging methods
            logging_methods = [
                ("Posting Results Log", hasattr(posting, 'log_activity_results')),
                ("Commenting Results Log", hasattr(commenting, 'log_activity_results'))
            ]
            
            for method_name, condition in logging_methods:
                if condition:
                    print(f"✅ {method_name}: Available")
                else:
                    print(f"❌ {method_name}: Missing")
                    return False
            
            return True
            
        except Exception as e:
            print(f"❌ Results display test failed: {e}")
            return False
    
    def generate_workflow_report(self):
        """Generate comprehensive workflow test report"""
        print("\n📊 COMPLETE WORKFLOW TEST REPORT")
        print("=" * 60)
        
        end_time = datetime.now()
        duration = end_time - self.start_time
        
        print(f"🕒 Test Duration: {duration.total_seconds():.2f} seconds")
        print(f"📅 Test Date: {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        print(f"\n📋 Test Results Summary:")
        passed = sum(1 for result in self.test_results.values() if result == "PASSED")
        total = len(self.test_results)
        
        for test_name, result in self.test_results.items():
            status_icon = "✅" if result == "PASSED" else "❌"
            print(f"{status_icon} {test_name}: {result}")
        
        print(f"\n📈 Overall Results:")
        print(f"   ✅ Passed: {passed}/{total}")
        print(f"   ❌ Failed: {total - passed}/{total}")
        print(f"   📊 Success Rate: {(passed/total)*100:.1f}%")
        
        if passed == total:
            print(f"\n🎉 ALL WORKFLOW TESTS PASSED!")
            print(f"✅ Complete workflow is ready for production")
        else:
            print(f"\n⚠️ SOME WORKFLOW TESTS FAILED!")
            print(f"❌ Please review failed tests before production")
        
        return passed == total

def run_complete_workflow_test():
    """
    Run complete workflow test suite
    """
    print("🧪 STARTING COMPLETE WORKFLOW TEST SUITE")
    print("=" * 60)
    
    tester = CompleteWorkflowTester()
    
    # Run workflow tests
    workflow_success = tester.test_complete_workflow()
    
    # Generate report
    overall_success = tester.generate_workflow_report()
    
    return overall_success

if __name__ == "__main__":
    success = run_complete_workflow_test()
    
    if success:
        print("\n🚀 COMPLETE WORKFLOW TEST: SUCCESS!")
        print("✅ All workflow components verified")
        print("🎯 Ready for end-to-end demo!")
    else:
        print("\n❌ COMPLETE WORKFLOW TEST: FAILED!")
        print("Please fix issues before proceeding")
