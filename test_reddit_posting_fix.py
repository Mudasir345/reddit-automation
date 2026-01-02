#!/usr/bin/env python3
"""
Test script for Reddit posting fix verification
Tests the enhanced Reddit 2024 posting functionality
"""

import sys
import os
import logging
from datetime import datetime

# Add the reddit_bot directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'reddit_bot'))

from reddit_bot.accounts.account_manager import AccountManager
from reddit_bot.phase2_activities.posting_activities import PostingActivities

def setup_logging():
    """Setup logging for test"""
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    logging.basicConfig(
        level=logging.INFO,
        format=log_format,
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(f"test_posting_fix_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
        ]
    )

def test_reddit_posting_fix():
    """Test the Reddit posting fix"""
    try:
        print("\n🧪 TESTING REDDIT POSTING FIX")
        print("=" * 60)
        
        # Setup logging
        setup_logging()
        logger = logging.getLogger(__name__)
        
        # Step 1: Load accounts
        print("\n📋 Step 1: Loading accounts...")
        account_manager = AccountManager()
        combined_accounts = account_manager.show_combined_status()
        
        if not combined_accounts:
            print("❌ No accounts found!")
            return False
        
        # Filter accounts with both sessions
        logged_in_accounts = []
        for account in combined_accounts:
            gmail_status = account_manager.check_session_status(account['email'])
            reddit_status = account_manager.check_reddit_session_status(account['email'])
            
            gmail_logged_in = "Session exists" in gmail_status or "Logged In" in gmail_status
            reddit_logged_in = "Session exists" in reddit_status or "Logged In" in reddit_status
            
            if gmail_logged_in and reddit_logged_in:
                logged_in_accounts.append(account)
        
        if not logged_in_accounts:
            print("❌ No accounts with both Gmail and Reddit sessions found!")
            print("💡 Please run 'Combined Gmail + Reddit Login' first")
            return False
        
        print(f"✅ Found {len(logged_in_accounts)} accounts with both sessions")
        
        # Step 2: Select first account for testing
        selected_account = logged_in_accounts[0]
        print(f"🎯 Testing with account: {selected_account['email']}")
        
        # Step 3: Initialize posting activities
        print("\n🚀 Step 3: Initializing posting activities...")
        posting_activities = PostingActivities()
        
        # Step 4: Test posting to test subreddit
        print("\n📝 Step 4: Testing post creation...")
        
        account_data = {
            'email': selected_account['email'],
            'password': selected_account['reddit_password']
        }
        
        test_subreddits = ['test']  # Safe test subreddit
        
        # Execute posting session
        result = posting_activities.execute_posting_session(account_data, test_subreddits)
        
        # Step 5: Analyze results
        print("\n📊 Step 5: Test Results Analysis")
        print("-" * 40)
        
        if result['status'] == 'COMPLETED':
            success_rate = result.get('success_rate', 0)
            print(f"✅ Test completed successfully!")
            print(f"📈 Success Rate: {success_rate:.1f}%")
            print(f"📝 Posts Attempted: {result['posts_attempted']}")
            print(f"✅ Posts Successful: {result['posts_successful']}")
            print(f"❌ Posts Failed: {result['posts_failed']}")
            
            if success_rate > 0:
                print("\n🎉 REDDIT POSTING FIX SUCCESSFUL!")
                print("✅ The enhanced Reddit 2024 compatibility is working")
                return True
            else:
                print("\n⚠️ POSTING STILL FAILING")
                print("❌ Need further investigation")
                
                # Show error details
                if result.get('errors'):
                    print("\n🔍 Error Details:")
                    for error in result['errors'][:3]:
                        print(f"   - {error}")
                
                return False
        else:
            print(f"❌ Test failed with status: {result.get('status', 'UNKNOWN')}")
            print(f"🔍 Error: {result.get('error', 'No error details')}")
            return False
    
    except Exception as e:
        print(f"❌ Critical test error: {e}")
        logger.error(f"Test error: {e}")
        return False

def main():
    """Main test function"""
    try:
        print("🧪 REDDIT POSTING FIX VERIFICATION TEST")
        print("=" * 60)
        print("This test will verify if the Reddit posting issues have been resolved")
        print("Make sure you have accounts with both Gmail and Reddit sessions active")
        
        input("\nPress Enter to start the test...")
        
        success = test_reddit_posting_fix()
        
        if success:
            print("\n🎉 TEST PASSED - Reddit posting fix is working!")
        else:
            print("\n❌ TEST FAILED - Reddit posting still has issues")
            print("💡 Check the logs for detailed error information")
        
        return 0 if success else 1
        
    except KeyboardInterrupt:
        print("\n\n👋 Test cancelled by user")
        return 1
    except Exception as e:
        print(f"\n❌ Fatal test error: {e}")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
